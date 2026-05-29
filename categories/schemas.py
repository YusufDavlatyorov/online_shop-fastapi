from pydantic import BaseModel, ConfigDict, Field


class CategoryFieldCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str | None = Field(default=None, min_length=2, max_length=140)
    field_type: str = Field(default="text", min_length=2, max_length=40)
    is_required: bool = False
    options: list[str] = Field(default_factory=list)


class CategoryFieldOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    name: str
    slug: str
    field_type: str
    is_required: bool
    options: str


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str | None = Field(default=None, min_length=2, max_length=140)
    description: str = Field(default="", max_length=1000)
    is_active: bool = True
    fields: list[CategoryFieldCreate] = Field(default_factory=list)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    slug: str | None = Field(default=None, min_length=2, max_length=140)
    description: str | None = Field(default=None, max_length=1000)
    is_active: bool | None = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
    is_active: bool
    fields: list[CategoryFieldOut] = Field(default_factory=list)
