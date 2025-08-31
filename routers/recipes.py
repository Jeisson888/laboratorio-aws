from typing import List
from uuid import uuid4
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from config.db_recipes import *
from models.Recipes import Recipe, ReviewModel
from schemas.recipe import recipesEntity, recipeEntity
import os
import shutil
import json
from datetime import datetime

from fastapi.responses import FileResponse
import mimetypes


recipes = APIRouter()
UPLOAD_DIR = "static/recipes"  
os.makedirs(UPLOAD_DIR, exist_ok=True)

@recipes.get("/recipes", response_model=list, tags = ["recipes"])
async def find_all_recipes():
    recipes = await get_all_recipes()
    if not recipes:
        raise HTTPException(status_code=404, detail="No recipes found")
    else:
        return recipesEntity(recipes)


@recipes.get("/recipes/{id}", tags = ["recipes"])
async def find_recipe_by_id(id:str):
    recipe = await get_one_recipe_by_id(id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    else:
        return JSONResponse(
        status_code=201,
        content={
            "message": "Recipe found successfully",
            "data": recipeEntity(recipe)  
        }
        )



@recipes.get("/recipeImage/{id}", tags=["recipes"])
async def find_recipe_by_id(id: str):
    recipe = await get_one_recipe_by_id(id)
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    # Convertimos el documento
    recipe_data = recipeEntity(recipe)

    # Si no hay imágenes en la receta
    if not recipe_data.get("images"):
        raise HTTPException(status_code=404, detail="No images found for this recipe")
    
    # Tomamos la primera imagen (ajusta si quieres devolver más)
    image_path_relative = recipe_data["images"][0]  
    
    # Construimos la ruta absoluta en el sistema de archivos
    full_path = os.path.join(UPLOAD_DIR, os.path.basename(image_path_relative))
    
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail="Image file not found on server")
    mime_type, _ = mimetypes.guess_type(full_path)
    # Devolvemos el archivo de imagen
    return FileResponse(full_path, media_type=mime_type or "application/octet-stream")



@recipes.get("/recipes/filters/{text}")
async def find_recipes_by_text(text: str):
    response = await get_recipes_by_text_filter(text)
    if not response:
        raise HTTPException(status_code=404, detail="No recipes found with the given text")
    else:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Recipes found successfully",
                "data": recipesEntity(response)
            }
        )


@recipes.post("/recipes/filters", tags = ["recipes"])
async def find_recipes_by_filters(request: Request):
    filters = await request.json()
    response = await get_recipes_by_filters(filters)
    if not response:
        raise HTTPException(status_code=404, detail="No recipes found with the given filters")
    else:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Recipes found successfully",
                "data": recipesEntity(response)
            }
        )
    
    
@recipes.put("/recipes/{recipe_id}", response_model=dict,tags = ["recipes"])
async def update_recipe(recipe_id: str, recipe_data: str = Form(...), images: List[UploadFile] = File(...)):
    try:
        #Borrar imagen antigua
        recipe_later = await recipesCollection.find_one({"_id": ObjectId(recipe_id)})
        url_images_act = recipe_later.get("images", [])
        for url in url_images_act:
            #Eliminar la imagen del sistema de archivos de la carpeta
            path_to_delete = f".{url}"  # ejemplo: ./static/recipes/imagen1.jpg
            if os.path.exists(path_to_delete):
                os.remove(path_to_delete)
                print(f"Imagen eliminada: {path_to_delete}")
            else:
                print(f"Imagen no encontrada para eliminar: {path_to_delete}")
                
        # 1. Cargar JSON del campo único
        data = json.loads(recipe_data)
        data["created_at"] = datetime.utcnow().isoformat() + 'Z'
        data["images"] = []  # Inicialmente vacío

        image_paths = []

        # 3. Guardar imágenes en carpeta usando el ID
        for image in images:
            ext = image.filename.split('.')[-1]
            title_slug = data['title'].lower().replace(' ', '-').replace('_', '-')
            filename = f"{recipe_id}.{ext}"
            path = os.path.join(UPLOAD_DIR, filename)

            with open(path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)

            image_paths.append(f"/static/recipes/{filename}")

          # 2. Actuaizar el documento
        data["images"] = image_paths  # Actualizar las imágenes en los datos
        recipe_update = await update_recipe_by_id(recipe_id, data)
        
        if not recipe_update:
            raise HTTPException(status_code=400, detail="Error creating recipe")

        return JSONResponse(
            status_code=201,
            content={
                "message": "Recipe created successfully",
                "data": recipeEntity(recipe_update)
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@recipes.post("/recipes", tags=["recipes"])
async def save_recipe(recipe_data: str = Form(...), images: List[UploadFile] = File(...)):
    try:
        # 1. Cargar JSON del campo único
        data = json.loads(recipe_data)
        data["created_at"] = datetime.utcnow().isoformat() + 'Z'
        data["images"] = []  # Inicialmente vacío

        # 2. Primero guardar el documento en Mongo para obtener el ID
        recipe = await create_recipe(data)
        if not recipe:
            raise HTTPException(status_code=400, detail="Error creating recipe")

        recipe_id = recipe["_id"]  # Ya es str, como lo devuelves en create_recipe
        image_paths = []

        # 3. Guardar imágenes en carpeta usando el ID
        for image in images:
            ext = image.filename.split('.')[-1]
            title_slug = data['title'].lower().replace(' ', '-').replace('_', '-')
            filename = f"{recipe_id}.{ext}"
            path = os.path.join(UPLOAD_DIR, filename)

            with open(path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)

            image_paths.append(f"/static/recipes/{filename}")

        # 4. Actualizar el documento con las rutas de las imágenes
        await recipesCollection.update_one(
            {"_id": ObjectId(recipe_id)},
            {"$set": {"images": image_paths}}
        )

        # 5. Recuperar la receta ya actualizada (opcional)
        updated_recipe = await recipesCollection.find_one({"_id": ObjectId(recipe_id)})

        return JSONResponse(
            status_code=201,
            content={
                "message": "Recipe created successfully",
                "data": recipeEntity(updated_recipe)
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@recipes.delete("/recipes/{recipe_id}", tags = ["recipes"])
async def delete_recipe(recipe_id: str):
    result = await delete_recipe_by_id(recipe_id)
    if result:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Recipe deleted successfully"
            }
        )
    else:
        raise HTTPException(status_code=404, detail="Recipe not found")


@recipes.post("/recipes/{recipe_id}/reviews", tags = ["recipes"])
async def create_review(recipe_id: str, review_data: ReviewModel):
    recipe = await create_review_for_recipe(recipe_id, review_data.model_dump(by_alias=True))
    if recipe:
        return JSONResponse(
            status_code=201,
            content={
                "message": "Review created successfully",
                "data": recipeEntity(recipe) 
            }
        )
    raise HTTPException(status_code=404, detail="Recipe not found")


@recipes.get("/categories/regions", tags = ["categories"])
async def find_categories_regions():
    categories = await get_categories_regions()
    if not categories:
        raise HTTPException(status_code=404, detail="No categories found")
    else:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Categories found successfully",
                "data": categories
            }
        )
      
        
@recipes.get("/categories/difficulty", tags = ["categories"])
async def find_categories_difficulty():
    categories = await get_categories_difficulty()
    if not categories:
        raise HTTPException(status_code=404, detail="No categories found")
    else:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Categories found successfully",
                "data": categories
            }
        )
      
        
@recipes.get("/categories/ingredients", tags = ["categories"])
async def find_categories_ingredients():
    categories = await get_categories_ingredients()
    if not categories:
        raise HTTPException(status_code=404, detail="No categories found")
    else:
        return JSONResponse(
            status_code=200,
            content={
                "message": "Categories found successfully",
                "data": categories
            }
        )