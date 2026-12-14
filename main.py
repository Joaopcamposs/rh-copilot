import logging
import os
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from models import FuncionarioResumo, RHRequest
from agent import apagar_conversa, responder_pergunta
from auth import criar_token, get_user_from_bearer
from pdf_generator import gerar_pdf_relatorio
from db import autenticar, criar_banco
from permissoes import AcessoNegado, buscar_autorizado

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_banco()
    yield


app = FastAPI(lifespan=lifespan, swagger_ui_parameters={"persistAuthorization": True})


@app.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if not autenticar(form.username, form.password):
        raise HTTPException(
            status_code=401,
            detail="Usuário ou senha inválidos.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": criar_token(form.username), "token_type": "bearer"}


def autorizar(user: dict, nome: str) -> FuncionarioResumo:
    """Valida o acesso do usuário ao funcionário, traduzindo os erros para HTTP."""
    try:
        return buscar_autorizado(user, nome)
    except AcessoNegado as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


def responder(user: dict, req: RHRequest, nome: str | None) -> dict:
    sessao_id = req.sessao_id or uuid.uuid4().hex
    if nome:  # valida o acesso antes de chamar o agente
        autorizar(user, nome)
    try:
        resposta = responder_pergunta(req.pergunta, user, nome, sessao_id)
    except Exception:
        logger.exception("Erro ao consultar o assistente")
        raise HTTPException(status_code=500, detail="Erro ao processar a pergunta.")
    return {"resposta": resposta, "sessao_id": sessao_id}


# Rotas síncronas (def): o FastAPI as executa em threads e não bloqueia o servidor
@app.post("/assistente-funcionario")
def assistente_funcionario(req: RHRequest, user=Depends(get_user_from_bearer)):
    nome = user["nome"] if user["tipo"] == "funcionario" else req.nome
    return {**responder(user, req, nome), "tipo_usuario": user["tipo"]}


@app.post("/assistente-gestor")
def assistente_gestor(req: RHRequest, user=Depends(get_user_from_bearer)):
    if user["tipo"] != "gestor":
        raise HTTPException(
            status_code=403, detail="Apenas gestores podem consultar a equipe."
        )
    return responder(user, req, req.nome)


@app.post("/assistente-rh")
def assistente_rh(req: RHRequest, user=Depends(get_user_from_bearer)):
    if user["tipo"] != "rh":
        raise HTTPException(status_code=403, detail="Apenas o RH pode usar esta rota.")
    return responder(user, req, req.nome)


@app.delete("/conversas/{sessao_id}", status_code=204)
def apagar_conversa_rota(sessao_id: str, user=Depends(get_user_from_bearer)):
    apagar_conversa(user, sessao_id)


@app.get("/relatorio-funcionario")
def relatorio_funcionario(nome: str, user=Depends(get_user_from_bearer)):
    dados = autorizar(user, nome)
    caminho_pdf = gerar_pdf_relatorio(dados)
    return FileResponse(
        caminho_pdf,
        media_type="application/pdf",
        filename=f"relatorio_{dados.nome.replace(' ', '_')}.pdf",
        background=BackgroundTask(os.remove, caminho_pdf),
    )
