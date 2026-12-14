from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

TOKENS = {
    "funcionario": {"tipo": "funcionario", "nome": "João Silva"},
    "gestor": {"tipo": "gestor", "nome": "Maria Gerente"},
    "rh": {"tipo": "rh", "nome": "Carlos RH"},
}

bearer_scheme = HTTPBearer(auto_error=True)


def get_user_from_bearer(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
) -> dict:
    token = credentials.credentials
    user = TOKENS.get(token)
    if not user:
        raise HTTPException(status_code=401, detail="Token inválido.")
    return user
