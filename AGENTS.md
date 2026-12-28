# AGENTS.md

Panduan untuk AI agent dan anggota tim yang mengerjakan repo ini. Baca sebelum mengubah kode.
Kalau menemukan kesalahan yang berulang, tambahkan pelajarannya di bagian **Pelajaran** di bawah.

## Proyek

- Sistem parkir pintar berbasis CCTV. Spesifikasi lengkap: [docs/PRD-Sistem-Parkir-CCTV.md](docs/PRD-Sistem-Parkir-CCTV.md).
- Komponen: `backend/` (FastAPI, dikerjakan sekarang), `worker/` (AI, nanti), `dashboard/` (React, nanti).
- Bahasa komunikasi dengan pemilik repo: **Bahasa Indonesia**. Nama tabel, kolom, dan istilah domain juga bahasa Indonesia sesuai PRD.

## Lingkungan

- OS Windows, shell **PowerShell 5.1**. Jangan pakai `&&`, `||`, `rm -rf`, `head`, `grep`. Pakai `;` dan cmdlet PowerShell.
- Python resmi: `C:\Users\zahyr\AppData\Local\Programs\Python\Python312\python.exe`.
  **Jangan** pakai `python` dari PATH, karena itu Python MSYS2 (`C:\msys64\ucrt64\bin\python.exe`) yang tidak cocok dengan wheel pip biasa.
- Virtualenv backend: `backend/.venv`. Jalankan perintah lewat `backend\.venv\Scripts\python.exe -m ...`.
- Windows tidak punya database zona waktu bawaan, jadi paket `tzdata` wajib ada agar `ZoneInfo("Asia/Jakarta")` jalan.
- PostgreSQL belum tentu terpasang. Docker tidak ada. **Jangan** memasang software sistem (winget, installer) tanpa izin eksplisit pemilik repo; permintaan `winget install` pernah ditolak.

## Git dan GitHub

- Akun GitHub: **RahmatHedo**, repo `RahmatHedo/smart-parking`.
- Identitas commit diatur lokal di repo ini (`user.name RahmatHedo`, `user.email hedorahmat@gmail.com`). Jangan ubah config global (milik akun lain, `jekyz-zzz`).
- URL remote **wajib** memuat username: `https://RahmatHedo@github.com/RahmatHedo/smart-parking.git`. Tanpa itu Git memakai kredensial akun lain dan push gagal 403.
- Jangan kerja langsung di `main`. Buat branch per pekerjaan: `feat/...`, `fix/...`, `docs/...`.
- Commit setiap ada kumpulan perubahan yang utuh. Format pesan: `tipe(scope): ringkasan`, misalnya `feat(backend): tambah endpoint login`.
- Push branch ke `origin`, lalu merge ke `main` lewat Pull Request di GitHub.

## Aturan backend

- **Tanpa ORM.** Query ditulis sebagai SQL mentah dengan psycopg 3, selalu memakai parameter `%s`, tidak pernah f-string atau penggabungan string untuk nilai.
- Lapisan dan arah ketergantungan: `routers → services → repositories`. Semua boleh memakai `core` dan `schemas`.
  - `routers/`: route + controller. Tipis, hanya memanggil service.
  - `services/`: aturan bisnis PRD bagian 8. Tidak tahu soal HTTP, kecuali melempar `AppError`.
  - `repositories/`: satu-satunya tempat SQL.
  - `schemas/`: Pydantic untuk request/response.
  - `core/`: config, koneksi DB, keamanan, error, dependency auth.
- Koneksi pool berjalan dalam mode **autocommit**. Setiap operasi tulis wajib dibungkus `with conn.transaction():` di service.
- Error selalu lewat `AppError(status, KODE, pesan)` agar format respons seragam (PRD bagian 11).
- Waktu selalu `timestamptz` / `datetime` ber-zona waktu. Perhitungan shift dan tanggal memakai Asia/Jakarta.
- Uang selalu `int` rupiah.

## Migrasi database

- File di `backend/db/migrations/NNNN_nama.sql`, dijalankan berurutan oleh `python -m app.cli migrate`.
- File migrasi yang sudah di-commit **tidak boleh diubah**. Perubahan skema selalu lewat file baru.
- Riwayat migrasi tersimpan di tabel `schema_migrations`.
- Hindari karakter `%` di file migrasi.

## Pengujian

- `backend\.venv\Scripts\python.exe -m pytest` dari folder `backend`.
- Test unit (`tests/unit`) tidak butuh database. Test API (`tests/api`) otomatis dilewati jika `TEST_DATABASE_URL` tidak bisa dihubungi.
- Jangan pakai SQLite untuk test; constraint dan enum PostgreSQL harus ikut teruji.

## Pelajaran

- 2026-12-28: Push pertama gagal 403 karena remote tanpa username memakai kredensial `jekyz-zzz`. Solusi: URL remote memuat `RahmatHedo@`.
- 2026-12-28: `python` di PATH adalah MSYS2, bukan CPython resmi. Selalu pakai path Python312 resmi atau venv.
- 2026-12-28: Pemilik repo memilih tanpa ORM (bukan Prisma/SQLAlchemy). Jangan menambahkan ORM tanpa diminta.
