# CreditWise AI

A Flask-based educational fintech demo that helps a user review credit habits, track card utilisation, receive rule-based suggestions, and explore hypothetical scenarios.

## Run on Windows (PowerShell)

1. Extract the ZIP.
2. Open the extracted `CreditWise-AI` folder in VS Code.
3. Open a terminal in that folder.
4. Create and activate a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

5. Install packages:

```powershell
pip install -r requirements.txt
```

6. Start the app:

```powershell
python app.py
```

7. Visit http://127.0.0.1:5000 and create an account.

The SQLite database is created automatically under the Flask instance folder.

## Features

- Account registration, login and logout
- Personal financial profile stored in SQLite
- Credit utilisation calculation
- Rule-based educational credit-health indicator
- Personalised habit recommendations
- Interactive what-if simulator
- Responsive dashboard with chart

## Important limitation

The displayed indicator is an illustrative educational heuristic only. It is not a CIBIL score, does not access any credit bureau, and must not be presented as a real score prediction or lending decision. Use fictional/sample data for demos.

## Before deployment

Change `SECRET_KEY` in `app.py`, disable Flask debug mode, add CSRF protection, and configure production hosting and HTTPS.
