from pydantic import BaseModel, Field
from typing import Optional


class FuncionarioResumo(BaseModel):
    nome: str
    cargo: str
    departamento: str
    horas_extras_mes: float
    banco_horas: float
    faltas_ano: int
    atrasos_mes: int
    ferias_vencidas: bool
    dias_ferias_disponiveis: int
    ultimo_afastamento: Optional[str] = None
    gestor: Optional[str] = None  # Nome do gestor direto


class RHRequest(BaseModel):
    pergunta: str
    nome: Optional[str] = None  # Se for funcionário, pode omitir
    sessao_id: Optional[str] = Field(
        None, max_length=64
    )  # Omita para iniciar uma conversa


class UserContext(BaseModel):
    tipo: str  # "funcionario" ou "gestor"
    nome: str
