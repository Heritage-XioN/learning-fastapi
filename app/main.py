# orm example check the newly created files and folders

from fastapi import FastAPI
from app.routers import auth
from .database import engine
from . import models
from .routers import post, user, auth


models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)

# remember to follow proper naming conventions when creating your endpoints


@app.get("/")
def read_root():
    return {"message": "hello Worhhld"}
