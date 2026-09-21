import requests

BASE_URL = "http://localhost:5000"

class User_Model():
    # Initialize the User_Model with name, email, and password
    def __init__(self, name="", email="", password=""):
        self.name = name
        self.email = email
        self.password = password

    # Get user information as a dictionary
    def get_userinfo(self):
        return {
            "name": self.name,
            "email": self.email,
            "password": self.password
        }
    
    def _post(self, endpoint, user_data, success_status):
        try:
            response = requests.post(
                f"{BASE_URL}{endpoint}",
                json=user_data,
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

    # Save the user to the database
    def Save_User(self):
        # Code to save the user to the database
        user_data = self.get_userinfo()

        # Send a POST request to the /register endpoint of the Flask API
        try:
            response = requests.post(f"{BASE_URL}/register", json=user_data)

            # Handle the response from the API
            if response.status_code == 201:
                print("User saved successfully")
            elif response.status_code == 409:
                print("Email is already registered")
            elif response.status_code == 400:
                print("Missing required fields:", response.json().get("missing", []))
            else:
                print("Unexpected error saving user:", response.json().get("error", "Unknown error"))
        except requests.RequestException as e:
            print(f"Error saving user: {e}")
        pass


    def Login_User(self):
        success, data = self._post(
            "/login",
            {
                "email": self.email,
                "password": self.password
            },
            200
        )
        if success and not all(
            field in data for field in ("user_id", "name", "email")
        ):
            return False, {
                "Error": "The server returned incomplete user information."
            }

        return success, data