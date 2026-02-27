from pydantic import BaseModel, Field

class Post(BaseModel):
    userId: int = Field(..., ge=1)
    id: int = Field(..., ge=1)
    title: str
    body: str

class PostCreate(BaseModel):
    userId: int = Field(..., ge=1)
    title: str
    body: str