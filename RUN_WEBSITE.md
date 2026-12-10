# Run the website (Windows)

Easiest: double-click `run_website.bat`. It installs everything and opens the site.

Open PowerShell inside the `Mall-Customer-Segmentation` folder.

## Backend + frontend together (one terminal)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python backend\app.py
```
Open: http://127.0.0.1:5000

## Frontend on its own port (optional, second terminal)
Keep the backend running, then:
```powershell
cd frontend
python -m http.server 8000
```
Open: http://127.0.0.1:8000

## API endpoints
- GET  /api/health
- GET  /api/summary
- GET  /api/profiles
- GET  /api/evaluation
- GET  /api/customers?gender=Female&cluster=0
- POST /api/predict   body: {"age": 30, "income": 60, "spending": 70}

Stop the server with Ctrl + C.
