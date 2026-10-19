import requests

BASE_URL = "http://localhost:5000"

class Workout_Model():
    def __init__(self, user_id="", exercise_id=None, workout_type=None, weight=0, reps=0, workout_date=""):
        self.user_id = user_id
        self.exercise_id = exercise_id
        self.workout_type = workout_type
        self.weight = weight
        self.reps = reps
        self.workout_date = workout_date


    def get_workoutinfo(self):
        return {
            "user_id": self.user_id,
            "exercise_id": self.exercise_id,
            "workout_type": self.workout_type,
            "weight": self.weight,
            "reps": self.reps,
            "workout_date": self.workout_date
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
        success, data = self._post("/workouts", workout_data, 201)
        if success:
            return True, data.get("message", "Workout saved successfully")
        return False, data["error"]

    # Static method to get workouts for a specific user
    @staticmethod
    def Get_Exercises():
        try:
            response = requests.get(f"{BASE_URL}/exercises", timeout=10)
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

    # Static method to get workouts for a specific user
    @staticmethod
    def Get_Workouts(user_id):
        try:
            response = requests.get(f"{BASE_URL}/workouts/{user_id}", timeout=10)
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