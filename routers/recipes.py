from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from database import recipes_collection
from models import RecipeCreate, Recipe, RecipeUpdate  # твои pydantic модели
import re   # ← для re.escape

router = APIRouter(
    prefix="/recipes",
    tags=["recipes"]
)

@router.post("/", response_model=Recipe, status_code=201)
def create_recipe(recipe: RecipeCreate):
    recipe_dict = recipe.model_dump()
    recipe_dict["created_at"] = datetime.utcnow()
    result = recipes_collection.insert_one(recipe_dict)
    new_recipe = recipes_collection.find_one({"_id": result.inserted_id})
    new_recipe["_id"] = str(new_recipe["_id"])
    return new_recipe

@router.get("/", response_model=List[Recipe])
def get_recipes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None
):
    query = {}
    if category:
        query["category"] = category

    cursor = recipes_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    recipes = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        recipes.append(doc)
    return recipes

@router.get("/by-ingredients", response_model=List[Recipe])
def find_by_ingredients(
    ingredients: List[str] = Query(...),
    match_all: bool = Query(False)
):
    if not ingredients:
        raise HTTPException(400, "Укажите хотя бы один ингредиент")

    # Текущая логика (для сравнения)
    if match_all:
        query = {"ingredients.name": {"$all": ingredients}}
    else:
        query = {"ingredients.name": {"$in": ingredients}}

    print("Сформированный query:", query)

    cursor = recipes_collection.find(query).limit(20)
    results = [{**doc, "_id": str(doc["_id"])} for doc in cursor]

    print("Найдено документов:", len(results))
    if results:
        print("Первый найденный рецепт (title):", results[0].get("title", "нет названия"))

    return results

@router.get("/search", response_model=List[Recipe])
def search_by_title(
    title: str = Query(..., min_length=1, description="Часть названия рецепта (нечувствительно к регистру)"),
    limit: int = Query(20, ge=1, le=50, description="Максимальное количество результатов"),
    skip: int = Query(0, ge=0, description="Пропустить первые N результатов (пагинация)")
):
    """
    Поиск рецептов по части названия (например: "борщ", "омлет", "тест")
    """
    # Создаём регулярное выражение для поиска без учёта регистра
    regex_pattern = f".*{re.escape(title)}.*"   # экранируем специальные символы
    
    query = {
        "title": {"$regex": regex_pattern, "$options": "i"}  # "i" = case-insensitive
    }
    
    cursor = recipes_collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
    
    results = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        results.append(doc)
    
    return results

@router.patch("/{recipe_id}", response_model=Recipe)
def update_recipe(recipe_id: str, update_data: RecipeUpdate):
    """
    Обновить рецепт частично (можно изменить только некоторые поля)
    """
    if not ObjectId.is_valid(recipe_id):
        raise HTTPException(status_code=400, detail="Неверный формат ID")

    # преобразуем пришедшие данные в словарь (исключаем поля, которые не передали)
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if not update_dict:
        raise HTTPException(status_code=400, detail="Не переданы поля для обновления")

    # добавляем время обновления
    update_dict["updated_at"] = datetime.utcnow()

    result = recipes_collection.update_one(
        {"_id": ObjectId(recipe_id)},
        {"$set": update_dict}
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Рецепт не найден или ничего не изменилось")

    # возвращаем обновлённый документ
    updated_recipe = recipes_collection.find_one({"_id": ObjectId(recipe_id)})
    if updated_recipe:
        updated_recipe["_id"] = str(updated_recipe["_id"])
        return updated_recipe

    raise HTTPException(status_code=404, detail="Рецепт не найден после обновления")

@router.get("/{recipe_id}", response_model=Recipe)
def get_recipe(recipe_id: str):
    if not ObjectId.is_valid(recipe_id):
        raise HTTPException(status_code=400, detail="Неверный формат ID")
    recipe = recipes_collection.find_one({"_id": ObjectId(recipe_id)})
    if not recipe:
        raise HTTPException(status_code=404, detail="Рецепт не найден")
    recipe["_id"] = str(recipe["_id"])
    return recipe

@router.get("/stats/top-ingredients")
def top_ingredients(limit: int = Query(10, ge=1, le=50)):
    pipeline = [
        {"$unwind": "$ingredients"},
        {"$group": {"_id": "$ingredients.name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": limit}
    ]
    result = list(recipes_collection.aggregate(pipeline))
    return result

@router.delete("/{recipe_id}", status_code=204)
def delete_recipe(recipe_id: str):
    """
    Удалить рецепт по ID
    Возвращает 204 No Content при успехе
    """
    if not ObjectId.is_valid(recipe_id):
        raise HTTPException(status_code=400, detail="Неверный формат ID")

    result = recipes_collection.delete_one({"_id": ObjectId(recipe_id)})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Рецепт не найден")

    return None   # 204 — нет тела ответа