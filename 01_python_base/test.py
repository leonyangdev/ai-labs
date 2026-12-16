
from pydantic import BaseModel


class UserRead(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool


print(type(UserRead))
print(isinstance(UserRead, type))  # True
