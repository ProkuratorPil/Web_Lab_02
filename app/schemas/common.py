from pydantic import BaseModel, Field
from typing import Optional


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Описание ошибки")


class MessageResponse(BaseModel):
    message: str = Field(..., description="Основное сообщение ответа")
    detail: Optional[str] = None