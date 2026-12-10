import os

import jwt
from dotenv import load_dotenv
from jwt import InvalidTokenError
from fastapi import HTTPException

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY', '')
ALGORITHM = 'HS256'

def createToken(data: dict) -> str:
    return jwt.encode(payload=data, key=SECRET_KEY, algorithm=ALGORITHM)

def validateToken(token: str) -> dict:
    try:
        return jwt.decode(token, key=SECRET_KEY, algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail='Token inválido o expirado')
