from typing import Optional
from sqlmodel import Field, SQLModel

class UserBase(SQLModel):
    username: str = Field(unique=True, index=True)
    full_name: str
    role: str = "staff"  # "admin", "receptionist", "staff"
    is_active: bool = True

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int

class UserUpdate(SQLModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
