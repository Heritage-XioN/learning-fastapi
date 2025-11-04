from typing import List, Optional
from fastapi import APIRouter, Depends, FastAPI, Response, status, HTTPException
from sqlmodel import Session
from ..database import get_db
from .. import models, schema, oauth2


router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)


@router.get("/", response_model=List[schema.Post])
# setting up query parameters for limit, offset, search
# limit decides the number of post that is recieved at the endpoint. the value provide in there is the default value.
# offset uses the value provided in the skip parameter to skip over items starting from the first entry to the specified skip value
# search just does what it's name implies it searches and filters out all items that is matching your search params
# example usage in browser. eg: url/posts?limit=specified-value&skip=specified-value&search=specified-value
def get_posts(db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user), limit: int = 5, skip: int = 0, search: Optional[str] = ""):
    posts = db.query(models.Post).filter(
        models.Post.title.contains(search)).limit(limit).offset(skip).all()
    return posts


# use the status_code parameter to select the appropriate http status code
@router.post('/', status_code=status.HTTP_201_CREATED, response_model=schema.Post)
def create_post(post: schema.CreatePost, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    # the ** in post.model_dump() works like the javascript spreed operator
    new_post = models.Post(owner_id=current_user.id,  # pyright: ignore[reportAttributeAccessIssue]
                           **post.model_dump())
    db.add(new_post)
    db.commit()
    # this is used to get the post that was created
    db.refresh(new_post)
    return new_post


# using path parameter to insert the id of a post and access the content of a single post obj from my_posts array/DB
@router.get('/{id}', response_model=schema.Post)
# path parameters returns strings so if you are expecting an integer kindly convert it as follows
def get_post(id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with id: {id} was not found")
    return post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    post_query = db.query(models.Post).filter(models.Post.id == id)
    deleted_post = post_query.first()
    if deleted_post == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")
    if deleted_post.owner_id != current_user.id:  # type: ignore
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            f"Not authorized to perform action")
    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}", response_model=schema.Post)
def update_post(id: int, updated_post: schema.CreatePost, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()
    if post == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")
    if post.owner_id != current_user.id:  # type: ignore
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            f"Not authorized to perform action")
    post_query.update(updated_post.model_dump(),  # type: ignore
                      synchronize_session=False)
    db.commit()
    return post_query.first()
