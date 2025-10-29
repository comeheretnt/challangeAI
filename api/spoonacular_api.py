import requests
from config import SPOONACULAR_API_KEY

def get_ingredients(dish_name):
    """Get basic ingredients for a dish"""
    try:
        url = f"https://api.spoonacular.com/recipes/complexSearch"
        params = {
            "query": dish_name,
            "number": 1,
            "apiKey": SPOONACULAR_API_KEY
        }
        response = requests.get(url, params=params)
        data = response.json()

        if data["results"]:
            recipe_id = data["results"][0]["id"]
            info_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
            info_params = {"apiKey": SPOONACULAR_API_KEY}
            info_res = requests.get(info_url, params=info_params).json()
            ingredients = [i["name"] for i in info_res["extendedIngredients"]]
            return ingredients
        return None
    except Exception as e:
        print("Error fetching ingredients:", e)
        return None

def get_detailed_ingredients(dish_name):
    """Get detailed ingredients with amounts"""
    print(f"Getting ingredients for: {dish_name}")
    
    # Fallback data cho bánh cuốn
    if dish_name == 'banh_cuon':
        print("Using fallback data for banh_cuon")
        return [
            {'name': 'Rice flour', 'amount': 200, 'unit': 'g'},
            {'name': 'Ground pork', 'amount': 150, 'unit': 'g'},
            {'name': 'Wood ear mushrooms', 'amount': 50, 'unit': 'g'},
            {'name': 'Shallots', 'amount': 30, 'unit': 'g'},
            {'name': 'Fish sauce', 'amount': 2, 'unit': 'tbsp'},
            {'name': 'Cooking oil', 'amount': 1, 'unit': 'tbsp'},
            {'name': 'Fried shallots', 'amount': 20, 'unit': 'g'},
            {'name': 'Cilantro', 'amount': 10, 'unit': 'g'}
        ]
    
    try:
        url = f"https://api.spoonacular.com/recipes/complexSearch"
        params = {
            "query": dish_name,
            "number": 1,
            "apiKey": SPOONACULAR_API_KEY
        }
        response = requests.get(url, params=params)
        data = response.json()

        if data["results"]:
            recipe_id = data["results"][0]["id"]
            info_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
            info_params = {"apiKey": SPOONACULAR_API_KEY}
            info_res = requests.get(info_url, params=info_params).json()
            
            ingredients = []
            for ingredient in info_res["extendedIngredients"]:
                ingredients.append({
                    "name": ingredient["name"],
                    "amount": ingredient["amount"],
                    "unit": ingredient["unit"]
                })
            print(f"Found ingredients from API: {len(ingredients)} items")
            return ingredients
        else:
            print(f"No results found in API for: {dish_name}")
            return None
    except Exception as e:
        print(f"Error fetching ingredients: {e}")
        return None

def get_nutrition_info(dish_name):
    """Get nutrition information for a dish"""
    print(f"Getting nutrition for: {dish_name}")
    
    # Fallback data cho bánh cuốn
    if dish_name == 'banh_cuon':
        print("Using fallback nutrition data for banh_cuon")
        return {
            'calories': 180,
            'protein': 12,
            'carbs': 25,
            'fat': 4
        }
    
    try:
        url = f"https://api.spoonacular.com/recipes/complexSearch"
        params = {
            "query": dish_name,
            "number": 1,
            "apiKey": SPOONACULAR_API_KEY
        }
        response = requests.get(url, params=params)
        data = response.json()

        if data["results"]:
            recipe_id = data["results"][0]["id"]
            nutrition_url = f"https://api.spoonacular.com/recipes/{recipe_id}/nutritionWidget.json"
            nutrition_params = {"apiKey": SPOONACULAR_API_KEY}
            nutrition_res = requests.get(nutrition_url, params=nutrition_params).json()
            
            nutrition_data = {
                "calories": nutrition_res.get("calories", "N/A"),
                "protein": nutrition_res.get("protein", "N/A"),
                "carbs": nutrition_res.get("carbs", "N/A"),
                "fat": nutrition_res.get("fat", "N/A")
            }
            print(f"Found nutrition from API: {nutrition_data}")
            return nutrition_data
        else:
            print(f"No nutrition results found in API for: {dish_name}")
            return None
    except Exception as e:
        print(f"Error fetching nutrition: {e}")
        return None