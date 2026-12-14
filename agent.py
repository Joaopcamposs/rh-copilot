import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from models import FuncionarioResumo

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
    temperature=0.2,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)


def responder_pergunta(pergunta: str, funcionario: FuncionarioResumo) -> str:
    prompt = f"""Você é um assistente de RH. Responda em português, usando apenas os dados abaixo.

Nome: {funcionario.nome}
Cargo: {funcionario.cargo}
Departamento: {funcionario.departamento}
Horas extras este mês: {funcionario.horas_extras_mes}
Banco de horas: {funcionario.banco_horas}
Faltas no ano: {funcionario.faltas_ano}
Atrasos este mês: {funcionario.atrasos_mes}
Férias vencidas: {"Sim" if funcionario.ferias_vencidas else "Não"}
Dias de férias disponíveis: {funcionario.dias_ferias_disponiveis}
Último afastamento: {funcionario.ultimo_afastamento or "Nenhum"}

Pergunta: {pergunta}"""
    return llm.invoke(prompt).text
