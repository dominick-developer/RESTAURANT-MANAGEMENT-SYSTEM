import os
from pathlib import Path

# 1. Create requirements.txt
requirements = """Django>=5.2.5,<6.0
dj-database-url>=2.1.0
psycopg[binary]>=3.1.0
python-dotenv>=1.0.0
qrcode[pil]>=8.0
pillow>=10.0
gunicorn>=21.0
whitenoise>=6.6
requests>=2.31
"""

Path("requirements.txt").write_text(requirements, encoding="utf-8")
print("[OK] requirements.txt")

# 2. Create .python-version (Render uses this)
Path(".python-version").write_text("3.12.7\n", encoding="utf-8")
print("[OK] .python-version (3.12.7)")

# 3. Create runtime.txt (backup for other hosts)
Path("runtime.txt").write_text("python-3.12.7\n", encoding="utf-8")
print("[OK] runtime.txt")

# 4. Create Procfile
Path("Procfile").write_text(
    "web: gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120\n",
    encoding="utf-8"
)
print("[OK] Procfile")

# 5. Create .gitignore
gitignore = """__pycache__/
*.py[cod]
*.sqlite3
db.sqlite3
.env
.venv/
venv/
env/
staticfiles/
media/
*.log
.DS_Store
.vscode/
.idea/
"""
Path(".gitignore").write_text(gitignore, encoding="utf-8")
print("[OK] .gitignore")

print()
print("=" * 60)
print("Production files created!")
print("=" * 60)