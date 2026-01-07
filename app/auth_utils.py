from datetime import datetime, timedelta
import os
import secrets

from jose import jwt
from passlib.context import CryptContext
from jose import JWTError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    raise RuntimeError(
        "JWT_SECRET não está definido nas variáveis de ambiente. "
        "Configure o arquivo .env com uma chave secreta forte."
    )

ALGO = os.getenv("JWT_ALGORITHM", "HS256")

def hash_pw(password: str) -> str:
    return pwd_context.hash(password)

def verify_pw(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)

def create_access_token(sub: str, user_id: int | None = None) -> str:
    #duracao de 1 hora
    to_encode = {
        "sub": sub,
        "type": "access",
        "exp": datetime.utcnow() + timedelta(hours=1),
    }
    if user_id is not None:
        to_encode["user_id"] = user_id
    return jwt.encode(to_encode, SECRET, algorithm=ALGO)

def create_refresh_token(sub: str, user_id: int | None = None) -> str:
    #expira em 7 dias
    to_encode = {
        "sub": sub,
        "type": "refresh",
        "exp": datetime.utcnow() + timedelta(days=7),
    }
    if user_id is not None:
        to_encode["user_id"] = user_id
    return jwt.encode(to_encode, SECRET, algorithm=ALGO)

def generate_refresh_token_string() -> str:
    return secrets.token_urlsafe(32)

def decode_token(token: str) -> dict:
    if not SECRET:
        raise RuntimeError("JWT_SECRET não está definido nas variáveis de ambiente")
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        return payload
    except JWTError:
        raise ValueError("Token inválido ou expirado")

def verify_token_type(payload: dict, expected_type: str) -> bool:
    #verifica se o token é do tipo esperado
    return payload.get("type") == expected_type
