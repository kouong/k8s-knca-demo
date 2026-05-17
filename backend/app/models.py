from pydantic import BaseModel, Field
from datetime import datetime


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class Task(BaseModel):
    id: int
    title: str
    created_at: datetime
