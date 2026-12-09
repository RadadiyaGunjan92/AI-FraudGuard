# AI FraudGuard

## Windows PowerShell — Run Steps

1. Extract this ZIP.
2. Open PowerShell in the project folder (the folder containing `manage.py`).
3. Create a fresh virtual environment:

```powershell
python -m venv venv
```

4. If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

5. Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

6. Install dependencies:

```powershell
pip install -r requirements.txt
```

If the project has no `requirements.txt`, install the packages listed in the existing project documentation/environment before continuing.

7. By default, the project uses SQLite and needs no database configuration. For optional MySQL, copy `.env.example` to `.env`, set `DB_ENGINE=mysql`, and enter your own database credentials.

8. Apply the existing migrations:

```powershell
python manage.py migrate
```

9. Create an admin user if required:

```powershell
python manage.py createsuperuser
```

10. Run the server:

```powershell
python manage.py runserver
```

11. Open:

http://127.0.0.1:8000/

## Important

- The existing ML/detection logic and URL structure should be kept unchanged.
- `venv` is intentionally not included in the ZIP.
- Password fields include show/hide controls.
- User/account changes must be saved through the existing Django database flow.
