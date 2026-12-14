import os
import sqlite3

from dotenv import load_dotenv
from pwdlib import PasswordHash

from models import FuncionarioResumo

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "rh.db")
hasher = PasswordHash.recommended()

# Dados de demonstração: (usuario, nome, tipo, cargo, departamento, horas_extras_mes,
# banco_horas, faltas_ano, atrasos_mes, ferias_vencidas, dias_ferias_disponiveis,
# ultimo_afastamento, gestor)
SEED = [
    ("joao", "João Silva", "funcionario", "Analista de RH", "Recursos Humanos",
     12.5, 5.0, 2, 1, True, 20, "2024-11-15", "Maria Gerente"),
    ("maria", "Maria Gerente", "gestor", "Gerente de Vendas", "Vendas",
     8.0, 10.0, 0, 0, False, 15, None, None),
    ("carlos", "Carlos RH", "rh", "Analista de RH", "Recursos Humanos",
     5.0, 8.0, 1, 0, False, 18, "2023-12-20", None),
]  # fmt: skip


def conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def criar_banco():
    """Cria a tabela e popula com os dados de demonstração (senha de todos: SENHA_DEMO)."""
    with conectar() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS funcionarios (
                usuario TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                cargo TEXT NOT NULL,
                departamento TEXT NOT NULL,
                horas_extras_mes REAL NOT NULL,
                banco_horas REAL NOT NULL,
                faltas_ano INTEGER NOT NULL,
                atrasos_mes INTEGER NOT NULL,
                ferias_vencidas INTEGER NOT NULL,
                dias_ferias_disponiveis INTEGER NOT NULL,
                ultimo_afastamento TEXT,
                gestor TEXT,
                senha_hash TEXT NOT NULL
            )"""
        )
        if conn.execute("SELECT COUNT(*) FROM funcionarios").fetchone()[0] == 0:
            senha_hash = hasher.hash(os.environ["SENHA_DEMO"])
            conn.executemany(
                "INSERT INTO funcionarios VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [(*linha, senha_hash) for linha in SEED],
            )


def autenticar(usuario: str, senha: str) -> bool:
    with conectar() as conn:
        row = conn.execute(
            "SELECT senha_hash FROM funcionarios WHERE usuario = ?", (usuario,)
        ).fetchone()
    return row is not None and hasher.verify(senha, row["senha_hash"])


def buscar_usuario(usuario: str) -> dict | None:
    with conectar() as conn:
        row = conn.execute(
            "SELECT usuario, nome, tipo FROM funcionarios WHERE usuario = ?", (usuario,)
        ).fetchone()
    return dict(row) if row else None


def _para_resumo(row: sqlite3.Row) -> FuncionarioResumo:
    dados = dict(row)
    dados["ferias_vencidas"] = bool(dados["ferias_vencidas"])
    return FuncionarioResumo(**{k: dados[k] for k in FuncionarioResumo.model_fields})


def buscar_dados_funcionario(nome: str) -> FuncionarioResumo:
    # todo: adicionar flag no empregado e verificar se ele tem a ia ativada
    with conectar() as conn:
        row = conn.execute(
            "SELECT * FROM funcionarios WHERE lower(nome) = lower(?)", (nome,)
        ).fetchone()
    if not row:
        raise ValueError(f"Funcionário '{nome}' não encontrado")
    return _para_resumo(row)


def listar_funcionarios() -> list[FuncionarioResumo]:
    with conectar() as conn:
        rows = conn.execute("SELECT * FROM funcionarios ORDER BY nome").fetchall()
    return [_para_resumo(row) for row in rows]
