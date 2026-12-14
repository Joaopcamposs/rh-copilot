import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from models import RHRequest, FuncionarioResumo
from agent import responder_pergunta
from auth import criar_token, get_user_from_bearer
from pdf_generator import gerar_pdf_relatorio
from db import autenticar, buscar_dados_funcionario, criar_banco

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


def buscar_autorizado(user: dict, nome: str) -> FuncionarioResumo:
    """Busca o funcionário, validando se o usuário pode acessar os dados dele."""
    proprio = nome.lower() == user["nome"].lower()
    if user["tipo"] == "funcionario" and not proprio:
        raise HTTPException(
            status_code=403, detail="Funcionário só pode consultar os próprios dados."
        )

    try:
        dados = buscar_dados_funcionario(nome)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if user["tipo"] == "gestor" and not proprio and dados.gestor != user["nome"]:
        raise HTTPException(
            status_code=403, detail="Gestor só pode consultar a própria equipe."
        )
    return dados


def responder(user: dict, pergunta: str, nome: str) -> str:
    dados = buscar_autorizado(user, nome)
    try:
        return responder_pergunta(pergunta, dados)
    except Exception:
        logger.exception("Erro ao consultar o assistente")
        raise HTTPException(status_code=500, detail="Erro ao processar a pergunta.")


# Rotas síncronas (def): o FastAPI as executa em threads e não bloqueia o servidor
@app.post("/assistente-funcionario")
def assistente_funcionario(req: RHRequest, user=Depends(get_user_from_bearer)):
    nome = user["nome"] if user["tipo"] == "funcionario" else req.nome
    if not nome:
        raise HTTPException(
            status_code=400, detail="Nome do funcionário é obrigatório para gestores."
        )
    resposta = responder(user, req.pergunta, nome)
    return {"resposta": resposta, "tipo_usuario": user["tipo"]}


@app.post("/assistente-gestor")
def assistente_gestor(req: RHRequest, user=Depends(get_user_from_bearer)):
    if user["tipo"] != "gestor":
        raise HTTPException(
            status_code=403, detail="Apenas gestores podem consultar a equipe."
        )
    if not req.nome:
        raise HTTPException(
            status_code=400, detail="É necessário informar o nome do funcionário."
        )
    return {"resposta": responder(user, req.pergunta, req.nome)}


@app.post("/assistente-rh")
def assistente_rh(req: RHRequest, user=Depends(get_user_from_bearer)):
    if user["tipo"] != "rh":
        raise HTTPException(status_code=403, detail="Apenas o RH pode usar esta rota.")
    if not req.nome:
        raise HTTPException(
            status_code=400, detail="É necessário informar o nome do funcionário."
        )
    return {"resposta": responder(user, req.pergunta, req.nome)}


@app.get("/relatorio-funcionario")
def relatorio_funcionario(nome: str, user=Depends(get_user_from_bearer)):
    dados = buscar_autorizado(user, nome)
    caminho_pdf = gerar_pdf_relatorio(dados)
    return FileResponse(
        caminho_pdf,
        media_type="application/pdf",
        filename=f"relatorio_{dados.nome.replace(' ', '_')}.pdf",
        background=BackgroundTask(os.remove, caminho_pdf),
    )
