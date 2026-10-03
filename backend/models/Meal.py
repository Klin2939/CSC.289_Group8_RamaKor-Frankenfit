import requests

BASE_URL = "http://localhost:5000"

class Meal_Model():
    def __init__(self, user_id="", meal_name="", protein=0, carbs=0, fat=0):
        self.user_id = user_id
        self.meal_name = meal_name
        self.protein = protein
        self.carbs = carbs
        self.fat = fat


    def get_mealinfo(self):
        return {
            "user_id": self.user_id,
            "meal_name": self.meal_name,
            "protein": self.protein,
            "carbs": self.carbs,
            "fat": self.fat
        }

    def _post(self, endpoint, meal_data, success_status):
            try:
                response = requests.post(
                    f"{BASE_URL}{endpoint}",
                    json=meal_data,
                    timeout=10
                )
            except requests.Timeout:
                return False, {
                    "error": "The server took too long to respond. Try again."
                }
            except requests.RequestException:
                return False, {
                    "error": "Cannot connect to the server. Make sure the Flask API is currently running."
                }
            try:
                data = response.json()
            except ValueError:
                return False, {
                    "error": f"The server returned an invalid response (HTTP {response.status_code})."
                }
            if not isinstance(data, dict):
                return False, {
                    "error": "The server returned an unexpected response."
                }
            if response.status_code != success_status:
                error = data.get(
                    "error",
                    f"Request failed (HTTP {response.status_code})."
                )
    
                missing = data.get("missing")
                if isinstance(missing, list) and missing:
                    error = f"{error}: {', '.join(str(field) for field in missing)}"
    
                return False, {"error": error}
    
            return True, data

    # Save the meal to the database
    def Save_Meal(self):
        # Code to save the meal to the database
        meal_data = self.get_mealinfo()
        success, data = self._post("/meals", meal_data, 201)
        if success:
            return True, data.get("message", "Meal saved successfully")
        return False, data["error"]

    @staticmethod
    def Get_Meals(user_id):
        try:
            response = requests.get(f"{BASE_URL}/meals/{user_id}", timeout=10)
        except requests.Timeout:
            return False, "The server took too long to respond. Try again."
        except requests.RequestException:
            return False, "Cannot connect to the server. Make sure the Flask API is currently running."

        if response.status_code != 200:
            return False, f"Request failed (HTTP {response.status_code})."

        try:
            data = response.json()
        except ValueError:
            return False, "The server returned an invalid response."

        if not isinstance(data, list):
            return False, "The server returned an unexpected response."

        return True, data