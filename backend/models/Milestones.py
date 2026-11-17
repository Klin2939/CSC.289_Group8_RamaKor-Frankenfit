import requests
from datetime import date

BASE_URL = "http://localhost:5000"

class Milestone_Model():
    def __init__(self, user_id, exercise_id = None, calorie_goal = 0, workout_goal = 0.0 ):
        self.user_id = user_id
        self.exercise_id = exercise_id
        self.calorie_goal = calorie_goal
        self.workout_goal = workout_goal
        

    def get_workoutgoal_info(self):
        return{
            "user_id": self.user_id,
            "exercise_id": self.exercise_id,
            "workout_goal": self.workout_goal
        }
    
    def get_caloriegoal_info(self):
        return{
            "user_id": self.user_id,
            "calorie_goal": self.calorie_goal
        }

    def _post(self, endpoint, milestone_data, success_status):
            try:
                response = requests.post(
                    f"{BASE_URL}{endpoint}",
                    json=milestone_data,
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
                return False, {"error": error}
    
            return True, data

    def Save_Calorie_Goal(self):
        milestone_data = self.get_caloriegoal_info()
        success, data = self._post("/calorie-goals", milestone_data, 201)
        if success:
            return True, data.get("message", "Calorie goal saved successfully")
        return False, data["error"]

    @staticmethod
    def Get_Calorie_Goal(user_id, day=None):
        day = (day or date.today()).isoformat()

        try:
            response = requests.get(
                f"{BASE_URL}/calorie-progress/{user_id}", 
                params={"start_date": day, "end_date":day},
                timeout=10
            )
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
        return True, data[0].get("calorie_goal")

    def Save_Workout_Goal(self):
        milestone_data = self.get_workoutgoal_info()
        success, data = self._post("/workout-goals", milestone_data, 201)
        if success:
            return True, data.get("message", "Workout goal saved successfully")
        return False, data["error"]

    @staticmethod
    def Get_Workout_Goal(user_id, exercise_id):
        try:
            response = requests.get(
                f"{BASE_URL}/workout-goals/{user_id}/exercises/{exercise_id}", 
                timeout=10
            )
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

        if not isinstance(data, dict):
            return False, "The server returned an unexpected response."
        return True, data.get("workout_goal")