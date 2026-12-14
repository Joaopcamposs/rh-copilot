from fastapi import FastAPI, Depends
from fastapi.responses import JSONResponse
from models import RHRequest
from agent import agent
from auth import get_user_from_bearer
from pdf_generator import gerar_pdf_relatorio
from fastapi.responses import FileResponse
from db import buscar_dados_funcionario

app = FastAPI(swagger_ui_parameters={"persistAuthorization": True})


@app.post("/assistente-funcionario")
async def assistente_funcionario(req: RHRequest, user=Depends(get_user_from_bearer)):
    try:
        nome = user["nome"] if user["tipo"] == "funcionario" else req.nome
        if not nome:
            return JSONResponse(
                status_code=400,
                content={"erro": "Nome do funcionário é obrigatório para gestores."},
            )
        mensagem = f"Pergunta: {req.pergunta}\nNome do funcionário: {nome}"
        resposta = agent.run(mensagem)
        return {"resposta": resposta, "tipo_usuario": user["tipo"]}
    except Exception as e:
        return JSONResponse(status_code=500, content={"erro": str(e)})


@app.post("/assistente-gestor")
async def assistente_gestor(req: RHRequest, user=Depends(get_user_from_bearer)):
    if user["tipo"] != "gestor":
        return JSONResponse(
            status_code=403,
            content={"erro": "Apenas gestores podem consultar outros funcionários."},
        )
    if not req.nome:
        return JSONResponse(
            status_code=400,
            content={"erro": "É necessário informar o nome do funcionário."},
        )
    mensagem = f"Pergunta: {req.pergunta}\nNome do funcionário: {req.nome}"
    resposta = agent.run(mensagem)
    return {"resposta": resposta}


@app.post("/assistente-rh")
async def assistente_rh(req: RHRequest, user=Depends(get_user_from_bearer)):
    if not req.nome:
        return JSONResponse(
            status_code=400,
            content={"erro": "É necessário informar o nome do funcionário."},
        )
    mensagem = f"Pergunta: {req.pergunta}\nNome do funcionário: {req.nome}"
    resposta = agent.run(mensagem)
    return {"resposta": resposta}


@app.get("/relatorio-funcionario")
async def relatorio_funcionario(nome: str, user=Depends(get_user_from_bearer)):
    # Funcionários só podem baixar o próprio relatório
    if user["tipo"] == "funcionario" and nome.lower() != user["nome"].lower():
        return JSONResponse(
            status_code=403,
            content={"erro": "Funcionário só pode gerar relatório próprio."},
        )

    try:
        dados = buscar_dados_funcionario(nome)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"erro": str(e)})

    caminho_pdf = gerar_pdf_relatorio(dados)
    return FileResponse(
        caminho_pdf,
        media_type="application/pdf",
        filename=f"relatorio_{nome.replace(' ', '_')}.pdf",
    )
