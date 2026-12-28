# Smart Parking — Sistem Parkir Pintar Berbasis CCTV

Sistem pemantau parkir pinggir jalan berbasis CCTV untuk menghitung estimasi pendapatan per shift dan merekonsiliasinya dengan setoran juru parkir.

- Spesifikasi lengkap: [docs/PRD-Sistem-Parkir-CCTV.md](docs/PRD-Sistem-Parkir-CCTV.md)
- Panduan kontributor & AI agent: [AGENTS.md](AGENTS.md)
- Panduan menjalankan backend: [backend/README.md](backend/README.md)

## Struktur repo

```text
├── backend/              FastAPI + MySQL/MariaDB (PyMySQL, tanpa ORM)
├── worker/               AI Worker: YOLO + ByteTrack (menyusul)
├── dashboard/            React (menyusul)
├── docs/                 PRD dan dokumentasi
├── docker-compose.yml    MySQL 8.0 + backend (opsional bila tidak memakai XAMPP)
└── AGENTS.md             Aturan repo & catatan lingkungan
```
