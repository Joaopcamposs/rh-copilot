from db import buscar_dados_funcionario, listar_funcionarios
from models import FuncionarioResumo


class AcessoNegado(Exception):
    pass


def pode_acessar(user: dict, dados: FuncionarioResumo) -> bool:
    proprio = dados.nome.lower() == user["nome"].lower()
    equipe = user["tipo"] == "gestor" and dados.gestor == user["nome"]
    return user["tipo"] == "rh" or proprio or equipe


def buscar_autorizado(user: dict, nome: str) -> FuncionarioResumo:
    """Busca o funcionário, validando se o usuário pode acessar os dados dele.

    Levanta AcessoNegado (sem permissão) ou ValueError (não encontrado).
    """
    if user["tipo"] == "funcionario" and nome.lower() != user["nome"].lower():
        raise AcessoNegado("Funcionário só pode consultar os próprios dados.")

    dados = buscar_dados_funcionario(nome)

    if not pode_acessar(user, dados):
        raise AcessoNegado("Gestor só pode consultar a própria equipe.")
    return dados


def listar_autorizados(user: dict) -> list[FuncionarioResumo]:
    """Todos os funcionários que o usuário pode acessar."""
    return [f for f in listar_funcionarios() if pode_acessar(user, f)]
