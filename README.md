# HR System

An internal web app for managing employee records and leave, built to replace BambooHR.

## Features

* Login, logout and password change
* Three roles: HR Administrator, Manager and Employee
* Employee records with department, manager, employment type and contacts
* Searchable people directory
* Private employee details visible only to HR, the employee and their manager
* Leave requests with balances, overlap checks and cancellation
* Leave approval or rejection by the manager or HR
* Admin panel for departments, leave types and public holidays
* Private employee documents, uploaded by HR
* Onboarding and offboarding checklists for HR, managers and employees
* Clock in and out, weekly timesheets and approval
* HR reports, CSV exports and an audit trail of changes

## Roadmap

Not built yet:

* Recruitment and performance reviews
* Payroll

## Tech stack

* Python 3.10 or newer
* Django 5.2
* Server rendered Django templates and plain CSS
* SQLite for local development, PostgreSQL optional

## Getting started

```bash
git clone <repository-url>
cd hr-system
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then:

1. Open `http://127.0.0.1:8000/admin` and add a department.
2. Open `http://127.0.0.1:8000/people/` and add employees.
3. Each employee logs in with their email and temporary password, then changes the password.

## Configuration

Local development needs no configuration. Settings are read from environment variables. A `.env` file is not loaded automatically.

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `DEBUG` | Set to `False` in production | `True` |
| `SECRET_KEY` | Required when `DEBUG` is `False` | Development key |
| `ALLOWED_HOSTS` | Comma separated host names | `localhost,127.0.0.1` |
| `DB_NAME` | Setting this switches to PostgreSQL | Not set (SQLite) |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | Empty |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |

## Project structure

```text
hr-system/
    accounts/     User model and roles
    employees/    Departments, records and directory
    leave/        Leave types, requests, approvals and tests
    config/       Settings and URLs
    templates/    Pages
    static/       Stylesheet
    manage.py
```

## Testing

```bash
python manage.py test
```

## Security

* Use made up data until the company approves real employee records.
* Never commit secrets or database files.
* Production hosting, static file serving and backups still need to be set up.

## Contributing

1. Create a feature branch.
2. Make your changes and add tests.
3. Use conventional commit messages.
4. Open a pull request for review.

## License

To be decided.
