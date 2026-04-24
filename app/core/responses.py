from pydantic import BaseModel
from typing import Generic, TypeVar, Optional
from datetime import datetime, timezone

T = TypeVar("T")


class StandardResponse(BaseModel, Generic[T]):
    request_id: str
    success: bool
    data: Optional[T] = None
    message: str
    timestamp: datetime

    @classmethod
    def ok(
        cls,
        data: T,
        message: str,
        request_id: str,
    ) -> "StandardResponse[T]":
        return cls(
            request_id=request_id,
            success=True,
            data=data,
            message=message,
            timestamp=datetime.now(timezone.utc),
        )

    @classmethod
    def fail(
        cls,
        message: str,
        request_id: str,
    ) -> "StandardResponse[None]":
        return cls(
            request_id=request_id,
            success=False,
            data=None,
            message=message,
            timestamp=datetime.now(timezone.utc),
        )