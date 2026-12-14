import os
import tempfile

os.environ.update(
    GOOGLE_API_KEY="teste",
    JWT_SECRET="segredo-de-teste-com-32-caracteres-ou-mais",
    SENHA_DEMO="senha-de-teste",
    DB_PATH=os.path.join(tempfile.mkdtemp(), "teste.db"),
)

import pytest
from fastapi.testclient import TestClient

import main

main.responder_pergunta = lambda pergunta, user, nome, sessao_id: (
    f"ok {user['nome']} sobre {nome}"
)


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as c:  # executa o lifespan (cria o banco)
        yield c


def login(client, usuario, senha="senha-de-teste"):
    return client.post("/token", data={"username": usuario, "password": senha})


def auth(client, usuario):
    token = login(client, usuario).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def post(client, rota, usuario, nome=None):
    return client.post(
        rota, json={"pergunta": "teste", "nome": nome}, headers=auth(client, usuario)
    )


def test_login_senha_errada(client):
    assert login(client, "joao", "errada").status_code == 401
    assert login(client, "ninguem").status_code == 401


def test_token_invalido(client):
    r = client.post(
        "/assistente-rh",
        json={"pergunta": "x", "nome": "Carlos RH"},
        headers={"Authorization": "Bearer invalido"},
    )
    assert r.status_code == 401


def test_token_expirado(client):
    import jwt
    from datetime import datetime, timedelta, timezone

    token = jwt.encode(
        {"sub": "carlos", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        "segredo-de-teste-com-32-caracteres-ou-mais",
        algorithm="HS256",
    )
    r = client.get(
        "/relatorio-funcionario?nome=Carlos RH",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 401


def test_funcionario_so_consulta_a_si_mesmo(client):
    r = post(client, "/assistente-funcionario", "joao", "Carlos RH")
    assert (
        r.status_code == 200 and "João Silva" in r.json()["resposta"]
    )  # nome ignorado
    assert post(client, "/assistente-rh", "joao", "Carlos RH").status_code == 403
    r = client.get(
        "/relatorio-funcionario?nome=Carlos RH", headers=auth(client, "joao")
    )
    assert r.status_code == 403


def test_gestor_so_consulta_a_equipe(client):
    assert post(client, "/assistente-gestor", "maria", "João Silva").status_code == 200
    assert post(client, "/assistente-gestor", "maria", "Carlos RH").status_code == 403
    assert post(client, "/assistente-rh", "maria", "João Silva").status_code == 403


def test_rh_consulta_qualquer_um(client):
    assert post(client, "/assistente-rh", "carlos", "Maria Gerente").status_code == 200
    assert post(client, "/assistente-rh", "carlos", "Ninguém").status_code == 404
    assert (
        post(client, "/assistente-rh", "carlos").status_code == 200
    )  # nome é opcional


def test_relatorio_pdf(client):
    r = client.get(
        "/relatorio-funcionario?nome=João Silva", headers=auth(client, "maria")
    )
    assert r.status_code == 200 and r.content.startswith(b"%PDF")


def test_sessao_id_e_devolvido_ou_gerado(client):
    r = client.post(
        "/assistente-rh",
        json={"pergunta": "x", "sessao_id": "abc"},
        headers=auth(client, "carlos"),
    )
    assert r.json()["sessao_id"] == "abc"
    assert len(post(client, "/assistente-rh", "carlos").json()["sessao_id"]) == 32


def test_conversa_isolada_por_usuario():
    from agent import thread_id

    joao = {"usuario": "joao", "nome": "João Silva", "tipo": "funcionario"}
    maria = {"usuario": "maria", "nome": "Maria Gerente", "tipo": "gestor"}
    assert thread_id(joao, "abc") != thread_id(maria, "abc")


def test_apagar_conversa(client):
    r = client.delete("/conversas/abc", headers=auth(client, "carlos"))
    assert r.status_code == 204
