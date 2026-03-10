from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Ingredient(BaseModel):
    name: str
    quantity: str                   # "200 г", "1 шт", "по вкусу" и т.д.
    optional: bool = False

class Step(BaseModel):
    number: int
    description: str

class RecipeCreate(BaseModel):
    title: str
    description: Optional[str] = None
    ingredients: List[Ingredient]
    steps: List[Step]
    category: Optional[str] = None          # "десерты", "супы", "салаты"...
    tags: List[str] = Field(default_factory=list)
    cooking_time_minutes: Optional[int] = None
    servings: Optional[int] = 4

class Recipe(RecipeCreate):
    id: str = Field(alias="_id")           # будет ObjectId → str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        populate_by_name = True             # позволяет использовать alias при сериализации
        json_encoders = {datetime: lambda v: v.isoformat()}
        
class RecipeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    ingredients: Optional[List[Ingredient]] = None
    steps: Optional[List[Step]] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    cooking_time_minutes: Optional[int] = None
    servings: Optional[int] = None

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}