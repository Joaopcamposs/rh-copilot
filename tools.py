from dataclasses import dataclass

from langchain.tools import ToolRuntime, tool

from models import FuncionarioResumo
from permissoes import AcessoNegado, buscar_autorizado, listar_autorizados


@dataclass
class Contexto:
    """Contexto da requisição: o usuário autenticado (vem do JWT, nunca do modelo)."""

    user: dict


def formatar(f: FuncionarioResumo) -> str:
    return f"""Nome: {f.nome}
Cargo: {f.cargo}
Departamento: {f.departamento}
Gestor: {f.gestor or "Nenhum"}
Horas extras este mês: {f.horas_extras_mes}
Banco de horas: {f.banco_horas}
Faltas no ano: {f.faltas_ano}
Atrasos este mês: {f.atrasos_mes}
Férias vencidas: {"Sim" if f.ferias_vencidas else "Não"}
Dias de férias disponíveis: {f.dias_ferias_disponiveis}
Último afastamento: {f.ultimo_afastamento or "Nenhum"}"""


# O parâmetro `runtime` é injetado pelo agente e não aparece para o modelo.
# Erros são devolvidos como texto para o modelo explicar ao usuário.
@tool
def consultar_funcionario(nome: str, runtime: ToolRuntime[Contexto]) -> str:
    """Consulta os dados de RH de um funcionário pelo nome completo: cargo, horas extras,
    banco de horas, faltas, atrasos, férias e último afastamento."""
    try:
        return formatar(buscar_autorizado(runtime.context.user, nome))
    except (AcessoNegado, ValueError) as e:
        return str(e)


@tool
def listar_funcionarios_acessiveis(runtime: ToolRuntime[Contexto]) -> str:
    """Lista os nomes dos funcionários que o usuário atual pode consultar
    (ele mesmo, a própria equipe ou todos, conforme o perfil)."""
    funcionarios = listar_autorizados(runtime.context.user)
    return "\n".join(f"- {f.nome} ({f.cargo})" for f in funcionarios)


@tool
def listar_ferias_vencidas(runtime: ToolRuntime[Contexto]) -> str:
    """Lista os funcionários com férias vencidas entre os que o usuário atual pode consultar."""
    vencidas = [
        f for f in listar_autorizados(runtime.context.user) if f.ferias_vencidas
    ]
    if not vencidas:
        return "Nenhum funcionário com férias vencidas."
    return "\n".join(
        f"- {f.nome}: {f.dias_ferias_disponiveis} dias disponíveis" for f in vencidas
    )
