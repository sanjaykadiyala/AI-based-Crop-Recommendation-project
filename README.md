# Crop Site

The project is split into two folders:

- `backend/` contains the Django project, app, and trained model files.
- `frontend/` contains the Django templates and static assets (CSS).

## Run locally

From the repository root, install dependencies and start Django:

```powershell
python -m pip install -r backend/requirements.txt
python backend/manage.py migrate
python backend/manage.py runserver
```

The local `.env` file and SQLite database stay in the repository root; Django
loads both from there.
