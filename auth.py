import os
from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv()

# Usuários de demonstração. Os tokens vêm do .env (TOKEN_FUNCIONARIO, TOKEN_GESTOR, TOKEN_RH)
USUARIOS = {
    "TOKEN_FUNCIONARIO": {"tipo": "funcionario", "nome": "João Silva"},
    "TOKEN_GESTOR": {"tipo": "gestor", "nome": "Maria Gerente"},
    "TOKEN_RH": {"tipo": "rh", "nome": "Carlos RH"},
}

TOKENS = {os.getenv(var): user for var, user in USUARIOS.items() if os.getenv(var)}

bearer_scheme = HTTPBearer(auto_error=True)


def get_user_from_bearer(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
) -> dict:
    token = credentials.credentials
    user = TOKENS.get(token)
    if not user:
        raise HTTPException(status_code=401, detail="Token inválido.")
    return user
