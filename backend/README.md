# Backend Smart Parking

FastAPI + PostgreSQL menggunakan **psycopg 3** (SQL mentah berparameter, tanpa ORM).

## Prasyarat

- Python 3.12 resmi (`C:\Users\zahyr\AppData\Local\Programs\Python\Python312\python.exe`)
- PostgreSQL 16+ (lokal atau cloud seperti Neon/Supabase) dengan ekstensi `btree_gist` (bawaan instalasi standar PostgreSQL)

## Setup lokal (PowerShell)

```powershell
cd backend
C:\Users\zahyr\AppData\Local\Programs\Python\Python312\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
# Edit .env: isi DATABASE_URL dan JWT_SECRET
```

## Migrasi database & buat admin pertama

```powershell
.\.venv\Scripts\python.exe -m app.cli migrate
.\.venv\Scripts\python.exe -m app.cli buat-admin --nama "Admin" --email admin@parkir.local
```

## Menjalankan server

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pytest
```

- `tests/unit/` berjalan tanpa database.
- `tests/api/` yang butuh database otomatis di-skip bila `TEST_DATABASE_URL` belum aktif.
