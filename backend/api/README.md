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
