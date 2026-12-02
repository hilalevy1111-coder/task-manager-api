# Screenshots

Screenshots of calls made in Swagger (`http://127.0.0.1:8000/docs`).

Test users:

| User | Role |
|------|------|
| `hailey` | admin |
| `sara` | secretary |
| `haily` | user |

## 1. Login returns a JWT

`POST /auth/login` as `haily` - returns `access_token`.

![Login returns JWT](screenshots/01-login-returns-jwt.png)

## 2. No token - 401 Unauthorized

`GET /tasks` without logging in.

![401 without token](screenshots/02-401-no-token.png)

## 3. Regular user gets only their own tasks - 200

`GET /tasks` as `haily` - only tasks where `user_id` is hers.

![User sees own tasks](screenshots/03-user-gets-own-tasks.png)

## 4. Regular user asks for all users - 403 Forbidden

`GET /users` as `haily`.

![403 user lists users](screenshots/04-403-user-lists-users.png)

## 5. Regular user opens someone else's task - 403 Forbidden

`GET /tasks/{id}` as `haily`, for a task that belongs to the admin.

![403 other user's task](screenshots/05-403-user-other-task.png)

## 6. Secretary reads all tasks - 200

`GET /tasks` as `sara` - tasks of all users.

![Secretary reads all](screenshots/06-secretary-reads-all.png)

## 7. Secretary tries to delete - 403 Forbidden

`DELETE /tasks/{id}` as `sara` - the secretary is read-only.

![403 secretary delete](screenshots/07-403-secretary-delete.png)

## 8. Admin updates another user's task - 200

`PUT /tasks/{id}` as `hailey`, on a task that belongs to `haily`.

![Admin updates any task](screenshots/08-admin-updates-any-task.png)

## 9. Registration always gives the "user" role - 201

`POST /auth/register` with `"role": "admin"` in the body - the answer still has `"role": "user"`.

![Register gives user role](screenshots/09-register-gives-user-role.png)
