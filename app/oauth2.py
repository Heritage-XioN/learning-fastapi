from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session
from app import models
from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer("login")

SECRET_KEY = "8c749cf7f2b124d6805378792e330a7889887a30242056db3977f99a3fb51db5"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_access_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        id: str = payload.get("user_id")  # type: ignore
        if id is None:
            raise credentials_exception
        token_data = id
    except JWTError:
        raise credentials_exception
    return token_data


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status.HTTP_401_UNAUTHORIZED, f"could not validate credentials", {"WWW_Authentication": "Bearer"})
    token = verify_access_token(token, credentials_exception)
    user_query = db.query(models.User).filter(
        models.User.id == token)
    user_check = user_query.first()
    return user_check
