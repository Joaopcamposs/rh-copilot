from langchain.tools import tool
from db import buscar_dados_funcionario
from cache import get_cached_resposta, set_cached_resposta


@tool
def consultar_funcionario(pergunta: str, nome: str) -> str:
    """Tool para responder perguntas sobre funcionário"""
    nome = nome.lower()
    cache_key = f"{nome}:{pergunta.strip().lower()}"

    resposta_cache = get_cached_resposta(cache_key)
    if resposta_cache:
        return resposta_cache

    try:
        funcionario = buscar_dados_funcionario(nome)
    except ValueError as e:
        return str(e)

    contexto = f"""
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
    """

    resposta = f"""Com base nos dados abaixo, responda à pergunta: "{pergunta}".

    {contexto}
    """
    set_cached_resposta(cache_key, resposta)
    return resposta
