import os
import tempfile

os.environ.update(
    GOOGLE_API_KEY="teste",
    JWT_SECRET="segredo-de-teste-com-32-caracteres-ou-mais",
    SENHA_DEMO="senha-de-teste",
    DB_PATH=os.path.join(tempfile.mkdtemp(), "tools.db"),
)

import pytest

import db
from tools import (
    Contexto,
    consultar_funcionario,
    listar_ferias_vencidas,
    listar_funcionarios_acessiveis,
)

JOAO = {"tipo": "funcionario", "nome": "João Silva"}
MARIA = {"tipo": "gestor", "nome": "Maria Gerente"}
CARLOS = {"tipo": "rh", "nome": "Carlos RH"}


@pytest.fixture(scope="module", autouse=True)
def banco():
    db.criar_banco()


class Runtime:  # simula o ToolRuntime injetado pelo agente
    def __init__(self, user):
        self.context = Contexto(user=user)


def chamar(ferramenta, user, **args):
    return ferramenta.func(runtime=Runtime(user), **args)


def test_modelo_nao_ve_o_parametro_de_usuario():
    for t in (
        consultar_funcionario,
        listar_funcionarios_acessiveis,
        listar_ferias_vencidas,
    ):
        assert "runtime" not in t.args and "user" not in t.args


def test_funcionario_so_ve_os_proprios_dados():
    assert "Cargo: Analista de RH" in chamar(
        consultar_funcionario, JOAO, nome="João Silva"
    )
    negado = chamar(consultar_funcionario, JOAO, nome="Maria Gerente")
    assert "Maria" not in negado and "só pode" in negado
    assert chamar(listar_funcionarios_acessiveis, JOAO).count("- ") == 1


def test_gestor_ve_a_equipe_mas_nao_o_rh():
    assert "João Silva" in chamar(consultar_funcionario, MARIA, nome="joão silva")
    assert "só pode" in chamar(consultar_funcionario, MARIA, nome="Carlos RH")
    lista = chamar(listar_funcionarios_acessiveis, MARIA)
    assert "João Silva" in lista and "Maria Gerente" in lista and "Carlos" not in lista


def test_rh_ve_todos():
    assert chamar(listar_funcionarios_acessiveis, CARLOS).count("- ") == 3
    assert "não encontrado" in chamar(consultar_funcionario, CARLOS, nome="Ninguém")


def test_ferias_vencidas_respeita_permissao():
    assert "João Silva" in chamar(listar_ferias_vencidas, CARLOS)
    assert "João Silva" in chamar(listar_ferias_vencidas, MARIA)
    assert "Nenhum" in chamar(
        listar_ferias_vencidas, {"tipo": "funcionario", "nome": "Carlos RH"}
    )
