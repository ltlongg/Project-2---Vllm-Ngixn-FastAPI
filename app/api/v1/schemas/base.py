"""
Pydantic Base Model extensions.
"""
from pydantic import BaseModel


class BaseSchema(BaseModel):
    """Base schema với config chung cho toàn bộ API."""

    model_config = {
        "from_attributes": True,
    }
