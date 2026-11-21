## Step 1: Initialize Database (skippable on repeat use)
Get to the `backend` folder. If you're in the root folder, change directories with the cd command:
```
cd backend
```

If you haven't initialized the SQLite database yet, initialize it with the project virtual environment:

```
..\.venv\Scripts\python.exe main.py
```

If you wish to restart your database delete the 'frankenfit.db' file under backend/models/ folders, then reinitialize.

## Step 2: Start Flask backend
From the `backend` directory, run:
```
..\.venv\Scripts\python.exe -m api.app
```

You should see some messages like:
```
* Serving Flask app 'app'
* Running on http://127.0.0.1:5000
```
⚠️ **Leave this terminal running!** The Flask server needs to stay on so the Tkinter app can communicate with the database via the API.

## Step 3: Launch Tkinter frontend app
Open a **second** terminal. (In VS Code, this should be `+` icon next to the Terminal tab.)

Make sure this time you're in the 'root' folder, not `backend`. If you are in `backend`, you can move up into the parent folder (which in this case is the root folder) with the following command:
```
cd ..
```

In the root folder, launch the application with the following command:
```
.\.venv\Scripts\python.exe -m frontend.main
```

If you get a `ModuleNotFoundError`, you can install all the required modules with the following command:
```
python -m pip install -r requirements.txt
```