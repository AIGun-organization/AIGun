import random
import string
import httpx
import aiohttp

import settings
import json
import time
import base64
import re
from uuid import UUID
from fastapi import HTTPException
from uuid6 import uuid7
from data import code
from data import msg
from typing import Dict, Optional
from middleware import Request
import redis.asyncio as aioredis
from jose import jwt, exceptions as jwt_exc, JWTError
from middleware.security import JWTGenerator
from app import services as common_services
from email_validator import validate_email, EmailNotValidError
from data.logger import create_logger
from apps.user.models import User
from cryptography.hazmat.primitives.asymmetric import ed25519
from apps.user import schemas
from apps.user import exceptions
from utils import wallet


logger = create_logger('/v1/user')


class UserServices:

    @staticmethod
    async def send_to_queue(request: Request, data: Dict, name: str = settings.FISSION_QUEUE):
        try:
            connection = request.context.amqp
            await connection.send(name, json.dumps(data).encode())
            return True

        except Exception as e:
            raise HTTPException(status_code=500)


    @staticmethod
    async def create_user(request: Request, user_data: schemas.UserRegisterRequest, invite_user_id: Optional[str]) -> Dict:


        email_key = f"aigun:user:email:{user_data.email}"
        email_lock = await redis_client.set(
            email_key,
            "creating",  
            ex=5,       
            nx=True     
        )
        custom_pk = str(uuid7())

        invite_code = await UserServices._generate_invite_code(request, custom_pk)

        if not email_lock:
            return {"code": code.CODE_USER_EXIST, "msg": msg.USER_ALREADY_EXIST}
        try:
            if invite_code is None:
                return {"code": code.CODE_USER_CREATE_FAIL, "msg": msg.USER_CREATE_FAIL}

            redis_client = request.context.mastercache.backend
            User.Meta.database = redis_client
   
            nickname = user_data.nickname.strip()[:20].strip()
            now = int(time.time())
            user = User(
                pk=custom_pk,
                email=user_data.email,
                nickname=nickname,
            )

            await user.save()

            async with redis_client.pipeline(transaction=True) as pipe:
                pipe.set(f"aigun:user:email:{user_data.email}", custom_pk)
                await pipe.execute()

            return {"code": code.CODE_OK, "msg": msg.SUCCESS, "data": user}
        except Exception as e:
            await redis_client.delete(email_key)
            await redis_client.delete(f"aigun:user:info:{custom_pk}")
            raise


    @staticmethod
    def create_access_token(payload: dict):
        to_encode = payload.copy()
        expire = time.time()  +  settings.EXPIRES_FOR_ACCESS_TOKEN
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.JWT_PRIVATE_KEY)

    @staticmethod
    def create_refresh_token(payload: dict):
        to_encode = payload.copy()
        expire = time.time()  +  settings.EXPIRES_FOR_REFRESH_TOKEN
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.JWT_PRIVATE_KEY)



user_services = UserServices()