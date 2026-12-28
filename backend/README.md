# Backend Smart Parking

FastAPI + MySQL / MariaDB (XAMPP) menggunakan **PyMySQL** (SQL mentah berparameter, tanpa ORM).

## Prasyarat

- Python 3.12 resmi (`C:\Users\zahyr\AppData\Local\Programs\Python\Python312\python.exe`)
- MySQL 8.0+ atau MariaDB 10.4+ (XAMPP Control Panel → nyalakan modul **MySQL** di port `3306`)

## Setup lokal dengan XAMPP (PowerShell)

1. Pastikan **MySQL** di XAMPP sedang menyala, lalu buat database `smartparking` (dan `smartparking_test` untuk pengujian) lewat phpMyAdmin atau terminal:

```powershell
& 'D:\xampp\mysql\bin\mysql.exe' -h 127.0.0.1 -u root -e "CREATE DATABASE IF NOT EXISTS smartparking CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; CREATE DATABASE IF NOT EXISTS smartparking_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

2. Siapkan virtualenv dan `.env`:

```powershell
cd backend
C:\Users\zahyr\AppData\Local\Programs\Python\Python312\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
# Edit .env bila user/password/port MySQL XAMPP berbeda dari default (root tanpa password)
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
- `tests/api/` berjalan memakai `TEST_DATABASE_URL` (`smartparking_test`).
