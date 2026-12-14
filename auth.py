import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from db import buscar_usuario

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("Defina JWT_SECRET no .env (veja .env.example).")
JWT_ALGORITHM = "HS256"
JWT_EXPIRA_MINUTOS = 60

# Fluxo OAuth2 "password": o cliente envia usuário/senha para /token e recebe um JWT
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def criar_token(usuario: str) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRA_MINUTOS)
    return jwt.encode(
        {"sub": usuario, "exp": expira}, JWT_SECRET, algorithm=JWT_ALGORITHM
    )


def get_user_from_bearer(token: str = Depends(oauth2_scheme)) -> dict:
    erro = HTTPException(
        status_code=401,
        detail="Token inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise erro
    user = buscar_usuario(payload.get("sub", ""))
    if not user:
        raise erro
    return user
