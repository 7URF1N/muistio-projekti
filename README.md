# SecureNotes – Cyber Security Base, Project I

SecureNotes is a Django app for writing private notes and sharing them with other users. It includes five security flaws from the OWASP Top 10 (2021) for a course project. Run it on your own computer with test accounts.

## Run the app

Install [Python 3.12](https://www.python.org/downloads/) and open a terminal in the folder that contains `manage.py`.

**Windows (PowerShell)**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver
```

Open [the app](http://127.0.0.1:8000/) and select **Register** to create a test account.

## Report and fixes

[REPORT.md](REPORT.md) explains each flaw and its fix. The [screenshots](screenshots/) show what changed. You can find the five fixes in [notes/views.py](notes/views.py), in comments marked `FIX 1` to `FIX 5`.
