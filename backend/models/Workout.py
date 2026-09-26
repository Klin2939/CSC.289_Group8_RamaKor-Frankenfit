import requests

BASE_URL = "http://localhost:5000"

class Workout_Model():
    def __init__(self, workout_name="", weight=0, reps=0, sets=0):
        self.workout_name = workout_name
        self.weight = weight
        self.reps = reps
        self.sets = sets

    def get_workoutinfo(self):
        return {
            "workout_name": self.workout_name,
            "weight": self.weight,
            "reps": self.reps,
            "sets": self.sets
        }

    def _post(self, endpoint, workout_data, success_status):
            try:
                response = requests.post(
                    f"{BASE_URL}{endpoint}",
                    json=workout_data,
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

    # Save the workout to the database
    def Save_Workout(self):
        # Code to save the workout to the database
        workout_data = self.get_workoutinfo()
        success, data = self._post("/", workout_data, 201)
        if success:
            return True, data.get("message", "Workout saved successfully")
        return False, data["error"]