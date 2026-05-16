from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional


class StudentBase(BaseModel):
    name: str
    email: EmailStr
    course: str


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    course: Optional[str] = None


class Student(StudentBase):
    id: str
    registration: int

    model_config = ConfigDict(from_attributes=True)
