import os

os.environ.update(
    GOOGLE_API_KEY="teste",
    TOKEN_FUNCIONARIO="tf",
    TOKEN_GESTOR="tg",
    TOKEN_RH="tr",
)

from fastapi.testclient import TestClient
import main

main.responder_pergunta = lambda pergunta, dados: f"ok {dados.nome}"
client = TestClient(main.app)


def post(rota, token, nome=None):
    return client.post(
        rota,
        json={"pergunta": "teste", "nome": nome},
        headers={"Authorization": f"Bearer {token}"},
    )


def test_token_invalido():
    assert post("/assistente-rh", "x", "Carlos RH").status_code == 401


def test_funcionario_so_consulta_a_si_mesmo():
    assert post("/assistente-funcionario", "tf").status_code == 200
    assert (
        post("/assistente-funcionario", "tf", "Carlos RH").status_code == 200
    )  # nome ignorado, usa o próprio
    assert post("/assistente-rh", "tf", "Carlos RH").status_code == 403
    assert (
        client.get(
            "/relatorio-funcionario?nome=Carlos RH",
            headers={"Authorization": "Bearer tf"},
        ).status_code
        == 403
    )


def test_gestor_so_consulta_a_equipe():
    assert post("/assistente-gestor", "tg", "João Silva").status_code == 200
    assert post("/assistente-gestor", "tg", "Carlos RH").status_code == 403
    assert post("/assistente-rh", "tg", "João Silva").status_code == 403


def test_rh_consulta_qualquer_um():
    assert post("/assistente-rh", "tr", "Maria Gerente").status_code == 200
    assert post("/assistente-rh", "tr", "Ninguém").status_code == 404


def test_relatorio_pdf():
    r = client.get(
        "/relatorio-funcionario?nome=João Silva", headers={"Authorization": "Bearer tg"}
    )
    assert r.status_code == 200 and r.content.startswith(b"%PDF")
