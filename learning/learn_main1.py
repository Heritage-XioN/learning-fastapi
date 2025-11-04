# this is the first file that focuses on getting you acquantrd with creating CRUD operations using some basic approaches

from typing import Optional
from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from random import randrange

app = FastAPI()

# schema for the data we are expecting from the user at a particular endpoint which in this case is Post
# always start the class name with a capital letter
# note that every value in the schema has to be provided except when its specified as optional or it has a default value


class Post(BaseModel):
    title: str
    content: str
    published: bool = True  # default value of True when nothing is provided
    # optional integer value when nothing is provided it resolves to the specified value of None
    rating: Optional[int] = None


my_post = [{'title': 'post 1', 'content': 'content 1', 'id': 1},
           {'title': 'post 2', 'content': 'content 2', 'id': 2}]

# fimd post function


def fimd_posts(id):
    for item in my_post:
        if item["id"] == id:
            return item


def find_index_post(id):
    for index, obj in enumerate(my_post):
        if obj["id"] == id:
            return index

# remember to follow proper naming conventions when creating your endpoints


@app.get("/")
def read_root():
    return {"message": "hello Worhhld"}


@app.get("/posts")
def get_posts():
    return {"data": my_post}

# #how to get data sent to an endpoint
# @app.post('/posts')
# def create_post(payload: dict = Body(...)):
#     print(payload)
#     return {'message': f"title {payload['title']} content:{payload['content']}"}


# testing the Post schema
# data is sent to this emdpoint and is recieved by the new_post variable
# if the data sent to this enpoint does not match the specifications of the Post schema an error will be returned
# use the status_code parameter to select the appropriate http status code
@app.post('/posts', status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    print(post)  # displays the data according to the Post schema/model
    # use this iteration if you want to get the data in json format. print postJSON to see whatt it looks like
    postJSON = post.model_dump(mode="json")
    # storing the value of post into the my_posts array/DB
    # used this to create a random id so its not important
    postJSON['id'] = randrange(0, 100000000)
    # adds the new post to the array/DB
    my_post.append(postJSON)
    return {'data': postJSON}


# using path parameter to insert the id of a post and access the content of a single post obj from my_posts array/DB
@app.get('/posts/{id}')
# path parameters returns strings so if you are expecting an integer kindly convert it as follows
def get_post(id: int, response: Response):
    post = fimd_posts(id)
    # handles what the user sees in the case of an error.
    # it should display an error message and set the appropriate http status code
    if not post:
        # method 1 (most prefered)
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with id: {id} was not found")
        # #method 2
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"message": f"post with id: {id} was not found"}
    return {'post_detail': post}


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    index = find_index_post(id)
    if index == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")
    # deletes the post with the specified id from the array/DB
    my_post.pop(index)
    # due to the http status code chosen we are not allowed to return any content so we just return the http status code
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    index = find_index_post(id)
    if index == None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"post with the id: {id} does not exist or has been deleted")

    postJSON = post.model_dump(mode="json")
    postJSON["id"] = id
    my_post[index] = postJSON
    return {'data': postJSON}
