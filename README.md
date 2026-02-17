# Backend Developer (Intern) Assignment

This project implements a scalable REST API with authentication, role-based access control, task CRUD, and a minimal frontend UI as required in the assignment document.

## Assignment Coverage

### Backend (Primary Focus)
- User registration and login with password hashing (`bcrypt`)
- JWT authentication (`PyJWT`)
- Role-based access (`user` and `admin`)
- CRUD for secondary entity (`tasks`)
- API versioning with `/api/v1/...`
- Validation and error handling
- Database schema in MySQL (`schema.sql`)
- API documentation (`openapi.yaml`)

### Frontend (Supportive)
- Minimal HTML/CSS/JS pages:
  - `/` for Register/Login
  - `/tasks` for protected dashboard
- Redirect to `/tasks` only after successful login
- `/tasks` guarded on client side (redirects to `/` when not logged in)
- Displays success/error messages from API responses

## Tech Stack
- Python 3.10+
- Flask
- MySQL
- bcrypt
- PyJWT
- python-dotenv

## Project Structure
```text
app.py
auth.py
db.py
schema.sql
seed.sql
requirements.txt
openapi.yaml
templates/
  index.html
  tasks.html
```

## Setup Instructions

1. Install dependencies:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Create `.env` in project root:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=backend_internshala
DB_PORT=3306
JWT_SECRET_KEY=replace_with_long_random_secret
```

3. Create DB and run SQL files:
```sql
CREATE DATABASE IF NOT EXISTS backend_internshala;
USE backend_internshala;
SOURCE C:/Users/Divyanshi Chauhan/OneDrive/Desktop/backendinternshala/schema.sql;
SOURCE C:/Users/Divyanshi Chauhan/OneDrive/Desktop/backendinternshala/seed.sql;
```

4. Run server:
```bash
python app.py
```

5. Open in browser:
- `http://127.0.0.1:5000/`

## API Endpoints (v1)
- `POST /api/v1/register`
- `POST /api/v1/login`
- `POST /api/v1/tasks` (logged-in user/admin)
- `GET /api/v1/tasks` (logged-in user/admin)
- `PUT /api/v1/tasks/<task_id>` (admin only)
- `DELETE /api/v1/tasks/<task_id>` (admin only)
- `GET /api/v1/admin/tasks` (admin only)

## Authorization Rules
- `user`:
  - can create tasks
  - can list own tasks
  - cannot edit/delete tasks
- `admin`:
  - can list all tasks
  - can edit/delete tasks

## API Documentation
- OpenAPI file: `openapi.yaml`

## Deliverables Mapping
- Backend project with setup docs: present
- Auth + CRUD APIs: present
- Basic frontend integrated with APIs: present
- API documentation: present (`openapi.yaml`)
- Scalability note: present below

## Scalability Note
- Keep application stateless and scale horizontally behind a load balancer.
- Add Redis for caching and token/session handling patterns.
- Add structured logging and centralized log monitoring.
- Add DB indexing and read replicas as data grows.
- Split modules (auth/tasks) into separate services if complexity increases.
