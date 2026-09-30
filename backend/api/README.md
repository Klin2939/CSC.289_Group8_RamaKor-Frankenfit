## POST /register

Request JSON:
- name
- email
- password

Responses:
| Code | Meaning |
| ----: | :------- |
| 201 | Registration successful |
| 400 | Missing required fields |
| 409 | Email already registered |

## POST /login

Request JSON:
- email
- password

Responses:
| Code | Meaning |
| ----: | :------- |
| 200 | Login successful |
| 400 | Missing required fields |
| 401 | Invalid email or password |

## POST /meals

Request JSON:
- user_id
- meal_name (optional)
- protein
- carbs
- fat

Responses:
| Code | Meaning |
| ---: | :------ |
| 201 | Meal added successfully |
| 400 | Missing or invalid fields |
| 404 | User ID not found |

## GET /meals/<user_id>
Returns all meals for that user, newest first.
