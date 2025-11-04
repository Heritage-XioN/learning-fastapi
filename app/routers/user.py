from fastapi import APIRouter, Depends, FastAPI, Response, status, HTTPException
from sqlmodel import Session
from ..database import get_db
from .. import models, schema, utils


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=schema.User)
def create_user(user: schema.UserCreate, db: Session = Depends(get_db)):
    hashed_password = utils.hash(user.password)
    user.password = hashed_password
    user_query = db.query(models.User).filter(models.User.email == user.email)
    user_check = user_query.first()
    if user_check:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            f"user with the email: {user.email} already exist pls login")
    # this is used to get the user that was created
    new_user = models.User(**user.model_dump())
    db.add(new_user)
    # this handles saving changes to tid
    db.commit()
    db.refresh(new_user)
    return new_user


# assignment build the route to get a specific user
@router.get("/{id}", status_code=status.HTTP_200_OK, response_model=schema.User)
def get_user(id: int, db: Session = Depends(get_db)):
    user_query = db.query(models.User).filter(models.User.id == id)
    user_check = user_query.first()
    if not user_check:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"user with the id: {id} does not exist pls create one")
    return user_check
