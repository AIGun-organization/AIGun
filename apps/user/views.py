import base64
import settings
from typing import Any

from fastapi import APIRouter, Body, Depends

from apps.user.services import VerificationService, UserServices
from apps.user import schemas
from data import code
from data import msg
from data.msg import logging_data
from views.render import APIResponse
from middleware.security import JWTGenerator
from settings import JWT_PRIVATE_KEY
from app.dependencies import request_init
from data.logger import create_logger
from apps.user import exceptions
from jose import JWTError





router = APIRouter(prefix='/api')
logger = create_logger('user')



@router.post("/v1/intel-user/register") # check
async def register(user_data: schemas.UserRegisterRequest, request = Depends(request_init(verify=False))):

    try:
        if user_data.invite_code is not None:
            invite_user = await VerificationService.verify_invite_code(request, user_data.invite_code)
            if invite_user.get("data", None):
                invite_user_id = invite_user["data"]
                is_obsolete = await slave_redis.hget(f"aigun:user:info:{invite_user_id}", "is_obsolete")
                if is_obsolete and is_obsolete.decode("utf-8") == "1":
                    return APIResponse(code=code.CODE_USER_NOT_EXIST, msg=msg.USER_NOT_EXIST)
            else:
                return APIResponse(code=invite_user["code"], msg=invite_user["msg"])

        user_info = msg_data["data"].model_dump()

        try:
            await request.context.mastercache.backend.delete(f"aigun:code:{user_data.email}")
        except Exception as e:
            pass

        payload = {
            "sub": user_info["pk"],
            "email": user_info["email"]
        }

        access_token = UserServices.create_access_token(payload)
        refresh_token = UserServices.create_refresh_token(payload)

        del user_info["organization_id"]
        del user_info["wallet_user_id"]

        return APIResponse(code=code.CODE_OK, msg=msg.SUCCESS, data={"user": user_info, "access_token": access_token, "refresh_token": refresh_token})

    except (exceptions.UserNotExistsException, exceptions.InvalidUserMessageException, exceptions.InvalidUserStateException, exceptions.InvalidRegisterMethodException) as e:
        logger.exception(logging_data.format(error_msg=None, real_error_msg=e.msg, user_id=None, ip=request.ip, method=request.method, url=request.url, query_params=get_query_params(request), body_data=user_data))
        return APIResponse(code=e.code, msg=e.msg)


@router.post("/v1/intel-user/refresh")
async def post_refresh_token(request = Depends(request_init())):

    try:
        payload = {"sub": request.user_id, "email": request.email}
        new_access_token = UserServices.create_access_token(payload)
        data = {
            "access_token": new_access_token
        }
        return APIResponse(data=data)
    except JWTError:
        return APIResponse(code=code.CODE_REFRESH_TOKEN_INVALID, msg=msg.REFRESH_TOKEN_INVALID, status_code=401)





