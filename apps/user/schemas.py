from typing import Optional

from pydantic import BaseModel, EmailStr, model_validator, field_validator
from uuid import UUID
from data.logger import create_logger
from data import code
from data import msg


logger = create_logger('user')

class EmailVerificationRequest(BaseModel):
    email: str
    verify_type: Optional[str] = None


class VerifyCodeRequest(BaseModel):
    email: str
    code: str


class UserRegisterRequest(BaseModel):
    nickname: str
    email: str
    verify_code: str

    @field_validator('nickname')
    def validate_name(cls, value):
        try:
            length = len(value.strip()[:20].strip())
            if length == 0:
                raise ValueError({
                    "code": code.CODE_NICKNAME_INVALID,
                     "msg": msg.NICKNAME_INVALID
                })

        except TypeError as e:
            return

        return value
