from fastapi import FastAPI,HTTPException,status,File,UploadFile,Form,Depends
from app.schemas import PostCreate,PostResponse
from app.db import Post,create_db_and_tables,get_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.image import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
import os
import uuid
import shutil
import tempfile

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app =FastAPI(lifespan=lifespan)

@app.post("/upload")
async def upload_file(
    file:UploadFile=File(...),
    caption:str=Form(""),
    session:AsyncSession=Depends(get_session)
):
    temp_file_path=None
    try:
        with tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file,temp_file)
        upload_result=imagekit.upload_file(
            file=open(temp_file_path,"rb"),
            file_name=file.filename,
            options=UploadFileRequestOptions(
                use_unique_file_name=True,
                folder="/fastapi_uploads"
            )
        )
        if upload_result.response.http_status_code == 200:
            post = Post(caption=caption,
                        url=upload_result.url,
                        filetype="video" if file.content_type.startswith("video/") else "image",
                        filename=upload_result.name)
            session.add(post)
            await session.commit()
            await session.refresh(post)
            return post
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Upload failed: {str(e)}")
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
      
    
            

      

   
@app.get("/feed")
async def get_feed(session:AsyncSession=Depends(get_session)):
    
    result=await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts=[row[0] for row in result.all()]
    posts_data=[]
    for post in posts:
        posts_data.append({
            "id":str(post.id),
            "caption":post.caption,
            "url":post.url,
            "filetype":post.filetype,
            "filename":post.filename,
            "created_at":post.created_at.isoformat()
        })
    return {"posts":posts_data}