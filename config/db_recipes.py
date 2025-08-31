from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from datetime import datetime

STRING_CONNECTION = "mongodb://admin:MiContraseñaSegura123@10.0.1.83:27017/recipesDB"


client = AsyncIOMotorClient(STRING_CONNECTION, connect=False)
database = client.recipesDB
recipesCollection = database.recipesCollection

'''
Functions to interact with the recipes collection in MongoDB
'''

async def get_one_recipe_by_id(recipe_id: str):
    recipe = await recipesCollection.find_one({"_id": ObjectId(recipe_id)})
    return recipe

async def get_all_recipes():
    recipes = []
    async for recipe in recipesCollection.find():
        recipes.append(recipe)
    return recipes

async def create_recipe(recipe_data: dict):
    exist_user = await exist_user_by_email(recipe_data["user"]["email"])
    if not exist_user:
        recipe_data["user"]["_id"] = ObjectId()
    else:
        user = await recipesCollection.find_one({"user.email": recipe_data["user"]["email"]})
        recipe_data["user"]["_id"] = user["_id"]
        
    recipe = await recipesCollection.insert_one(recipe_data)
    return {"_id": str(recipe.inserted_id), **recipe_data}

async def exist_user_by_email(email: str):
    user = await recipesCollection.find_one({"user.email": email})
    return user is not None

async def update_recipe_by_id(recipe_id: str, recipe_data):
    result = await recipesCollection.update_one({"_id": ObjectId(recipe_id)}, {"$set": recipe_data})
    if result.modified_count == 0:
        return {"error": "Recipe not found or no changes made"}
    else:
        recipe = await recipesCollection.find_one({'_id': ObjectId(recipe_id)})
        return recipe
    
async def delete_recipe_by_id(recipe_id: str):
    await recipesCollection.delete_one({"_id": ObjectId(recipe_id)})
    return True

async def create_review_for_recipe(recipe_id: str, review_data: dict):
    recipe = await recipesCollection.find_one({"_id": ObjectId(recipe_id)})
    if not recipe:
        return {"error": "Recipe not found"}
    
    if "reviews" not in recipe:
        recipe["reviews"] = []
    
    review_data["_id"] = ObjectId()
    review_data["created_at"] = datetime.utcnow()
    await recipesCollection.update_one(
        {"_id": ObjectId(recipe_id)},
        {"$push": {"reviews": review_data}}
    )
    return await recipesCollection.find_one({"_id": ObjectId(recipe_id)})

async def get_categories_regions():
    pipeline = [
        {
            "$group": {
                "_id": "$region"
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]
    regions = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return  [doc["_id"] for doc in regions]


async def get_categories_tags():
    pipeline = [
        {
            "$group": {
                "_id": "$tags"
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]
    tags = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return  [doc["_id"] for doc in tags]

async def get_categories_difficulty():
    pipeline = [
        {
            "$group": {
                "_id": "$difficulty"
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        }
    ]
    difficulty = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return  [doc["_id"] for doc in difficulty]

async def get_categories_ingredients():
    pipeline = [
        {"$unwind": "$ingredients"},
        {"$group": {"_id": "$ingredients.name"}},
        {"$sort": {"_id": 1}}
    ]
    results = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return [doc["_id"] for doc in results]

async def get_recipes_by_text_filter(text_filter: str):
    pipeline = [
        {
            "$match": {
                "$or": [
                    {"title": {"$regex": text_filter, "$options": "i"}},
                    {"description": {"$regex": text_filter, "$options": "i"}}
                ]
            }
        }
    ]
    results = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return results

async def get_recipes_by_filters(filters):
    pipeline = []
    if "region" in filters and filters["region"] != None:
        pipeline.append({"$match": {"region": filters["region"]}})
    if "difficulty" in filters and filters["difficulty"] != None:
        pipeline.append({"$match": {"difficulty": filters["difficulty"]}})
    if "duration" in filters and filters["duration"]["min"] is not None and  filters["duration"]["max"]is not None :
        pipeline.append({"$match": {"duration_minutes": {"$lte": filters["duration"]["max"], "$gte": filters["duration"]["min"]}}})
    if "ingredients" in filters and filters["ingredients"] != None and len(filters["ingredients"]) > 0:        
        pipeline.append({"$match": {"ingredients.name": {"$in": filters["ingredients"]}}})
    if "text" in filters and filters["text"] != None and filters["text"].strip() != "":
        text_filter = filters["text"]
        pipeline.append({
            "$match": {
                "$or": [
                    {"title": {"$regex": text_filter, "$options": "i"}},
                    {"description": {"$regex": text_filter, "$options": "i"}}
                ]
            }
        })
    results = await recipesCollection.aggregate(pipeline).to_list(length=None)
    return results
