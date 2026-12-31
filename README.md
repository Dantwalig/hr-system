# HR System

Employee records, people directory and leave management, built with Django.

## Run

    python -m venv .venv
    source .venv/bin/activate    (Windows: .venv\Scripts\activate)
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Log in as the superuser, add a department at /admin, then add employees under People.
Use made up data until the company approves real employee records.
