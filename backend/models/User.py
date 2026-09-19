from flask import Flask, jsonify
import requests

BASE_URL = "http://localhost:5000"

class User_Model():
    # Initialize the User_Model with name, email, and password
    def __init__(self, name, email, password):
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