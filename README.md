# Smart Health Checkup System

A lightweight college mini project built with Flask, MySQL, Flask-SQLAlchemy, Bootstrap 5, Chart.js and ReportLab. Symptom insights are rule-based educational notes from `data/symptoms.json`; there is no ML model and no disease diagnosis.

## 1. Requirements

- Windows 10/11
- Python 3.10 or newer
- MySQL Server 8.x and MySQL Workbench (or another MySQL client)
- VS Code with the Python extension

## 2. Create the MySQL database

Start MySQL Server, open MySQL Workbench, connect to your local server, and run:

```sql
CREATE DATABASE smart_health CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

The application creates the `users` and `checkups` tables automatically on its first start. The MySQL account in `.env` must have permission to create and modify tables in this database.

## 3. Set up in VS Code (Windows PowerShell)

Open the `Smart-Health-Checkup` folder in VS Code. Open Terminal > New Terminal and run:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set a unique secret key and your MySQL password. Example:

```ini
SECRET_KEY=use-a-long-random-secret-here
FLASK_DEBUG=true
COOKIE_SECURE=false
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost/smart_health
```

If the password contains URL-reserved characters such as `@`, `#`, `/` or `:`, URL-encode them in the connection URL. Do not commit `.env` to version control.

If PowerShell blocks activation, run this once for the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 4. Run

```powershell
python app.py
```

Open `http://127.0.0.1:5000` in your browser. Register an account, log in, create a checkup, view the dashboard/history, and download a PDF report.

## 5. Database configuration

The default configuration expects MySQL at `localhost` with database `smart_health`. You can change the `DATABASE_URL` environment variable in `.env`. For a quick isolated code smoke-test only, a SQLite URL can be used temporarily:

```ini
DATABASE_URL=sqlite:///smart_health_test.db
```

The project is configured for MySQL as requested; SQLite is not the recommended submission setup.

## 6. Features and routes

| Route | Purpose |
|---|---|
| `/` | Landing page |
| `/register` | Account registration |
| `/login` | Login |
| `/logout` | POST logout |
| `/dashboard` | Counts, latest values, trend chart |
| `/checkup` | Validate, analyse and save a checkup |
| `/history` | Current user's saved records |
| `/report/<id>` | Download a PDF report |

## 7. Validation and safety notes

- Passwords are stored as Werkzeug password hashes, never plaintext.
- Flask-Login protects dashboard, checkup, history and report routes.
- Queries for history and PDF reports are scoped to `current_user.id`.
- Flask-WTF CSRF protection is enabled for forms and logout.
- Inputs are validated on the server, including paired blood-pressure values.
- BMI categories use common adult reference ranges only. BMI is not a diagnosis; for children and teens, interpretation is different.
- Symptom content is educational and non-diagnostic. The app does not prescribe medication.
- For emergencies or severe symptoms, seek urgent medical help.

## 8. Manual test checklist

1. Register with a new email and password of at least 8 characters.
2. Log out, then log in with the same credentials.
3. Try a wrong password and confirm login is rejected.
4. Submit a checkup with height `170` cm and weight `65` kg. Expected BMI: about `22.5`.
5. Try invalid height/weight, an out-of-range optional measurement, or only one blood-pressure field; the form should show a validation message.
6. Submit symptoms and verify the result contains matching educational notes.
7. Open History and confirm the new row is saved.
8. Open the PDF report and verify its measurements and symptoms match the saved record.
9. Create a second account and verify it cannot see the first account's records (record URLs are ownership-checked).
10. Check the dashboard chart after saving multiple checkups.

## 9. Project structure

```text
Smart-Health-Checkup/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── README.md
├── templates/
├── static/css/style.css
├── static/js/script.js
├── data/symptoms.json
└── services/
    ├── __init__.py
    ├── health_analysis.py
    └── report_generator.py
```

Bootstrap and Chart.js are loaded from their public CDNs, so an internet connection is needed to load those frontend assets. Flask, database operations and PDF generation run locally.
