def recipeEntity(item) -> dict:
    """Map a recipe item to a dictionary."""
    return {
        "id": str(item["_id"]),
        "title": item["title"],
        "description": item["description"],
        #     { "name": "Harina", "quantity": "2", "unit": "tazas" },
        #  { "name": "Azúcar", "quantity": "1.5", "unit": "tazas" }
        "ingredients": [
                        {
                            "name": ing["name"],
                            "quantity": ing["quantity"],
                            "unit": ing["unit"]
                        } for ing in item.get("ingredients", [])
        ],
        "steps": item.get("steps", []),
        "region": item["region"],
        "images": item.get("images", []),
        "tags": item.get("tags", []),
        "difficulty": item["difficulty"],
        "duration_minutes": item["duration_minutes"],
        "created_at": item["created_at"].isoformat() if hasattr(item["created_at"], "isoformat") else item["created_at"],
        "user": {
            "id": str(item["user"].get("_id", "")),
            "name": item["user"]["name"],
            "email": item["user"]["email"],
            "location": {
                "city": item["user"]["location"]["city"],
                "department": item["user"]["location"]["department"]
            }
        },       
        "reviews": [
            {
                "id": str(review["_id"]),
                "user_name": str(review["user_name"]),
                "recipe_id": str(review["recipe_id"]),
                "rating": review["rating"],
                "comment": review["comment"],
                "created_at": review["created_at"].isoformat() if hasattr(review["created_at"], "isoformat") else review["created_at"]
            } for review in item.get("reviews", [])
        ]
}
    
def recipesEntity(entity) -> list:
    """Map a list of recipe items to a list of dictionaries."""
    if isinstance(entity, list):
        return [recipeEntity(item) for item in entity]
    return [recipeEntity(entity)] if entity else []