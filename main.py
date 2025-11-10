import io
from fastapi import APIRouter, FastAPI
from fastapi.responses import StreamingResponse
import httpx
import asyncio
import matplotlib.pyplot as plt
from pydantic import BaseModel
import json

import pandas as pd
import uvicorn

from models.Comment import Comment, Comments
from models.Photo import Photo, Photos


app = FastAPI()

router = APIRouter()


async def getComments() -> Comments:
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get("https://jsonplaceholder.typicode.com/comments")
            body = json.loads(resp.text)
            comments = [Comment(
                    postId=comment['postId'],
                    body=comment['body'],
                    name=comment['name'],
                    email=comment['email'],
                    id=comment['id']
                )
                        for comment in body ]
            return comments
        
        except httpx.RequestError as re:
            raise httpx.RequestError(message=re)
        
        except httpx.WriteError as we:
            raise httpx.WriteError(message=we)
        
async def getPhotos() -> Photos:
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get("https://jsonplaceholder.typicode.com/photos")
            body: list[object] = json.loads(resp.text)
            
            photos = [Photo(
                albumId=photo['albumId'],
                id=photo['id'],
                title=photo['title'],
                url=photo['url'],
                thumbnailUrl=photo['thumbnailUrl']
            ) for photo in body]
            
            return photos
        except httpx.RequestError as re:
            raise Exception(re)


def generateCommentsPerPost(df: pd.DataFrame) -> bool:
    try: 
        comments_per_post = df.groupby("postId").size()
        plt.figure(figsize=(12,6))
        plt.bar(comments_per_post.index, comments_per_post.values)
        plt.xlabel("Post ID")
        plt.ylabel("Number of Comments")
        plt.title("Comments per Post")
        plt.grid(True, alpha=0.3)
        plt.savefig('./comments_per_post.png')
        return True
    except Exception as e:
        print("An error occurred generating the plot for Comments per Post:",e)
        return False

def generateCommentsPerUser(df: pd.DataFrame) -> bool:    
    try: 
        comments_per_user = df.groupby("email").size()
        plt.figure(figsize=(12,6))
        plt.bar(comments_per_user.index, comments_per_user.values)
        plt.xlabel("Email")
        plt.ylabel("Number of Comments")
        plt.title("Comments per User")
        plt.grid(True, alpha=0.3)
        plt.savefig('./comments_per_user.png')
        return True
    except Exception as e:
        print("An error occurred generating the plot for Comments per user:",e)
        return False
    
@router.get("/comments-per-user")
async def commentsPerUser():
    comments = await getComments()
    return json.dumps(comments)

@router.get("/user-comments-per-post")
async def userCommentsPerPost():
    comments: list[Comment] = await getComments()
    dataframe = pd.DataFrame(comment.model_dump() for comment in comments)
    generated = generateCommentsPerUser(dataframe)
    img_buffer = io.BytesIO()
    if generated:
        with open('./comments_per_user.png', 'rb') as r:
            img_buffer.write(r.read()) 
        img_buffer.seek(0)
        return StreamingResponse(img_buffer, media_type="image/png")
    else:
        return {"error": "error"}

@router.get('/')
async def main():
   comments = await getComments() 
   dataframe = pd.DataFrame(comment.model_dump() for comment in comments) 
   
   generateCommentsPerPost(dataframe)
   generateCommentsPerUser(dataframe)
   
   photos = await getPhotos()
   print(len(photos))
   
   dataframe.to_csv('./comments.csv', sep=',', encoding='utf-8', index=False)
   return {
       "message": "Successfully retrieved photos",
       "photos": photos
    }
   
app.include_router(router)

if __name__ == "__main__":
    asyncio.run(main())
    uvicorn.run(app, host="0.0.0.0", port=8000)