# models.py
from pydantic import BaseModel
from typing import List
from datetime import date, time
import uuid

class FreeSlot(BaseModel):
    slot_date: date
    slot_time: time

class UserBase(BaseModel):
    name: str
    color: str

class UserUpdate(UserBase):
    pass

class User(UserBase):
    id: uuid.UUID
    avatar_url: str
    schedule: List[FreeSlot] = []

    class Config:
        from_attributes = True

