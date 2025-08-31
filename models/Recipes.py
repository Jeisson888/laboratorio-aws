from pydantic import BaseModel,GetCoreSchemaHandler, Field
from typing import List, Optional
from pydantic_core import core_schema
from typing import Any
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):

    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        return core_schema.no_info_wrap_validator_function(
            cls.validate,
            core_schema.str_schema()
        )

    @classmethod
    def validate(cls, v: str, info: core_schema.ValidationInfo) -> ObjectId:
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

class IngredientModel(BaseModel):
    name: str
    quantity: str
    unit: str

# Modelo de ubicación del usuario
class LocationModel(BaseModel):
    city: str
    department: str
    
class UserModel(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    email: str
    location: LocationModel


# Review o comentario
class ReviewModel(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_name: str
    recipe_id: PyObjectId
    rating: int
    comment: str
    created_at: datetime

class Recipe(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    title: str
    description: str
    ingredients: List[IngredientModel] = []
    steps: List[str]
    region: str
    images: List[str]
    difficulty: str
    duration_minutes: int
    created_at: datetime
    user: UserModel
    reviews: Optional[List[ReviewModel]] = []
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "title": "Sancocho de gallina campesina",
                "description": "Receta tradicional del suroccidente colombiano.",
                "ingredients": [
                    {"name": "Gallina", "quantity": "1", "unit": "entera"},
                    {"name": "Yuca", "quantity": "2", "unit": "kg"}
                ],
                "steps": [
                    "Poner la gallina a cocinar durante 1 hora.",
                    "Agregar la yuca, plátano y mazorca.",
                    "Cocinar por 40 minutos más."
                ],
                "region": "Valle del Cauca",
                "images": ["sancocho1.jpg", "preparacion.jpg"],
                "tags": ["tradicional", "caldo", "rural"],
                "difficulty": "media",
                "duration_minutes": 120,
                "created_at": "2025-06-04T10:00:00Z",
                "user": {
                    "_id": "665fa91c1f4b9e7c71e118c5",
                    "name": "Lucía Ramírez",
                    "email": "lucia@gmail.com",
                    "location": {"city": "Tunja", "department": "Boyacá"},
                    "joined_at": "2024-08-01T12:00:00Z"
                },
                "reviews": [
                    {
                        "_id": "665fa91c1f4b9e7c71e118d9",
                        "user_id": "665fa91c1f4b9e7c71e118c5",
                        "recipe_id": "665fa91c1f4b9e7c71e118c8",
                        "rating": 5,
                        "comment": "La receta fue deliciosa y muy clara.",
                        "created_at": "2025-06-02T10:30:00Z"
                    }
                ]
            }
        }