from pydantic import BaseModel, ConfigDict, Field


class AddressCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    phone: str = Field(min_length=5, max_length=50)
    country: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=1, max_length=120)
    street: str = Field(min_length=2, max_length=255)
    postal_code: str = Field(min_length=2, max_length=30)
    is_default: bool = False


class AddressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    full_name: str
    phone: str
    country: str
    city: str
    street: str
    postal_code: str
    is_default: bool
