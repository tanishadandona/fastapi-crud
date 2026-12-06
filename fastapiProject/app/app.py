from fastapi import FastAPI,HTTPException,status,File,UploadFile,Form,Depends
from app.schemas import PostCreate,PostResponse,UserRead,UserCreate,UserUpdate
from app.db import Post,User,create_db_and_tables,get_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.image import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
from imagekitio.models.ListAndSearchFileRequestOptions import ListAndSearchFileRequestOptions
import os
import uuid
import shutil
import tempfile
from app.user import auth_backend, current_active_user, fastapi_users

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app =FastAPI(lifespan=lifespan)

# Auth routes: POST /auth/register, POST /auth/jwt/login, POST /auth/jwt/logout
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate),
                   prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_auth_router(auth_backend),
                   prefix="/auth/jwt", tags=["auth"])
# GET/PATCH /users/me (needs the token)
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate),
                   prefix="/users", tags=["users"])

@app.post("/upload")
async def upload_file(
    file:UploadFile=File(...),
    caption:str=Form(""),
    session:AsyncSession=Depends(get_session),
    user:User=Depends(current_active_user)
):
    temp_file_path=None
    try:
        with tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file,temp_file)
        with open(temp_file_path,"rb") as f:
            upload_result=imagekit.upload_file(
                file=f,
                file_name=file.filename,
                options=UploadFileRequestOptions(
                    use_unique_file_name=True,
                    folder="/fastapi_uploads"
                )
            )
        if upload_result.response_metadata.http_status_code != 200:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY,
                                detail="ImageKit upload failed")
        post = Post(user_id=user.id,
                    caption=caption,
                    url=upload_result.url,
                    filetype="video" if (file.content_type or "").startswith("video/") else "image",
                    filename=upload_result.name,
                    file_id=upload_result.file_id)
        session.add(post)
        await session.commit()
        await session.refresh(post)
        return post
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Upload failed: {str(e)}")
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
      
    
            

      

   
@app.get("/feed")
async def get_feed(session:AsyncSession=Depends(get_session),
                   user:User=Depends(current_active_user)):
    result=await session.execute(
        select(Post).options(selectinload(Post.user)).order_by(Post.created_at.desc()))
    posts=[row[0] for row in result.all()]
    posts_data=[]
    for post in posts:
        posts_data.append({
            "id":str(post.id),
            "caption":post.caption,
            "url":post.url,
            "filetype":post.filetype,
            "filename":post.filename,
            "created_at":post.created_at.isoformat(),
            "owner_email":post.user.email if post.user else None,
            "is_owner":post.user_id==user.id,
        })
    return {"posts":posts_data}


@app.delete("/post/{post_id}")
async def delete_post(post_id:str,session:AsyncSession=Depends(get_session),
                      user:User=Depends(current_active_user)):
    try:
        post_uuid= uuid.UUID(post_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid post id")
    try:
        result=await session.execute(select(Post).where(Post.id==post_uuid))
        post=result.scalars().first()
        if not post:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Post not found")
        # Only the owner (or a superuser) may delete; old posts with no owner are open to any logged-in user.
        if post.user_id is not None and post.user_id!=user.id and not user.is_superuser:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You can only delete your own posts")
        file_id=post.file_id
        if not file_id:
            # Older posts were saved without file_id: look it up by name
            files=imagekit.list_files(options=ListAndSearchFileRequestOptions(
                search_query=f'name="{post.filename}"'
            )).list
            file_id=files[0].file_id if files else None
        if file_id:
            imagekit.delete_file(file_id=file_id)
        await session.delete(post)
        await session.commit()
        return {"detail":"Post deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Deletion failed: {str(e)}")
