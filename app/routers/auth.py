from fastapi import APIRouter, Depends, FastAPI, Response, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from ..database import get_db
from .. import models, schema, utils, oauth2

router = APIRouter(
    prefix="/login",
    tags=["Auth"]
)


@router.post("/", status_code=status.HTTP_200_OK, response_model=schema.login)
def login(cred: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user_query = db.query(models.User).filter(
        models.User.email == cred.username)
    user_check = user_query.first()
    if not user_check:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            f"Invalid credentials")
    if not utils.verify(cred.password, user_check.password):
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Invalid credentials")
    access_token = oauth2.create_access_token(data={"user_id": user_check.id})
    return {"token": access_token, "token_type": "bearer"}
