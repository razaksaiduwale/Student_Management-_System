# Student Management System

A Django-based web application for managing student records, authentication, and fee information.

## Main Features

- User signup, login, and logout
- Add, edit, view, and delete student records
- Student profile photos and contact details
- Branch and fee information tracking
- Student CSV export
- MySQL database support

## Technologies Used

- Python
- Django 5.2
- MySQL
- mysqlclient
- Pillow
- HTML/CSS templates

## Project Structure

```text
manage.py
student_management/   Django project settings and URLs
students/             Student application
templates/            HTML templates
static/               Static assets
media/                Uploaded media (ignored by Git)
```

The virtual environment directory is kept outside the repository in a normal setup. This project folder also contains a local `env/` virtual environment, so Git ignores the environment contents.

## Setup

### 1. Create and activate a virtual environment

From the project directory:

```powershell
py -m venv env
.\env\Scripts\Activate.ps1
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass` and try again.

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env`, then replace the placeholder values:

```powershell
Copy-Item .env.example .env
```

Required/available settings:

- `DJANGO_SECRET_KEY`: a unique, long random Django secret key
- `DJANGO_DEBUG`: `True` for local development, `False` in production
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`: MySQL connection settings

Never commit `.env` or real credentials.

### 4. Create and migrate the database

Create the configured MySQL database, for example:

```sql
CREATE DATABASE student_management;
```

Then apply migrations:

```powershell
python manage.py migrate
```

Optionally create an administrator account:

```powershell
python manage.py createsuperuser
```

### 5. Run the development server

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Author

Saidu
