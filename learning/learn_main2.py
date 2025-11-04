# this is a more standard approach for using the fastapi without an ORM

from typing import Optional
from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
import psycopg2
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel
from random import randrange
import time


app = FastAPI()


# schema for the data we are expecting from the user at a particular endpoint which in this case is Post
# always start the class name with a capital letter
# note that every value in the schema has to be provided except when its specified as optional or it has a default value
class Post(BaseModel):
    title: str
    content: str
    published: bool = True  # default value of True when nothing is provided
    # optional integer value when nothing is provided it resolves to the specified value of None
    # rating: Optional[int] = None


# creating DB connection logic with the psycopg2 driver for PostgreSQL
while True:
    try:
        conn = psycopg2.connect(host="localhost", database="fastapi", user="postgres",
                                password="heritage2001@", cursor_factory=RealDictCursor)
        cursor = conn.cursor()
        print('DB connection was sucessfull')
        break
    except Exception as error:
        print('DB connection failed')
        print('error', error)
        time.sleep(2)


# remember to follow proper naming conventions when creating your endpoints
@app.get("/")
def read_root():
    return {"message": "hello Worhhld"}


@app.get("/posts")
def get_posts():
    # using the cursor to get post from DB
    posts = cursor.execute("""SELECT * FROM posts""")
    posts = cursor.fetchall()
    return {"data": posts}


# use the status_code parameter to select the appropriate http status code
@app.post('/posts', status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    # using the cursor to insert post into the DB
    cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s)  RETURNING * """,
                   (post.title, post.content, post.published))
    new_post = cursor.fetchone()
    # use this so the changes can persist in the DB
    conn.commit()
    return {'data': new_post}


# using path parameter to insert the id of a post and access the content of a single post obj from my_posts array/DB
@app.get('/posts/{id}')
# path parameters returns strings so if you are expecting an integer kindly convert it as follows
def get_post(id: int):
    cursor.execute(""" SELECT * FROM posts WHERE id = %s """, (str(id),)
                   )  # this line be wrong in terms of safe/proper implementation
    post = cursor.fetchone()
    if not post:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with id: {id} was not found")
    return {'post_detail': post}


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    cursor.execute(
        """DELETE FROM posts WHERE id = %s RETURNING * """, (str(id),))
    deleted_post = cursor.fetchone()
    conn.commit()
    if deleted_post == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    cursor.execute("""UPDATE posts SET title=%s, content=%s, published=%s WHERE id = %s RETURNING * """,
                   (post.title, post.content, post.published, str(id),))
    updated_post = cursor.fetchone()
    conn.commit()
    if updated_post == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")
    return {'data': updated_post}
