# PRD Sistem Parkir Pintar Berbasis CCTV

Product Requirements Document · Versi 1.1 (draf) · 28 Desember 2026 · Tim Kerja Praktik

## 1. Ringkasan

Sistem ini membaca video CCTV parkir pinggir jalan, mengenali jenis kendaraan, mencatat berapa lama tiap kendaraan parkir, lalu menghitung estimasi pendapatan. Pengawas membandingkan estimasi itu dengan setoran juru parkir melalui dashboard web.

Nilai utamanya bukan jumlah kendaraan, melainkan jawaban atas satu pertanyaan: **apakah setoran hari ini wajar, dan kalau tidak, bukti mana yang perlu diperiksa?**

Bagian yang belum dipastikan pembina KP ditandai sebagai asumsi dan dikumpulkan di bagian 16.

## 2. Latar belakang dan masalah

- Parkir pinggir jalan tidak memiliki gate, sehingga kendaraan masuk dan keluar tidak tercatat otomatis.
- Pembayaran dipegang juru parkir, sementara pengawas tidak punya angka pembanding untuk memeriksa setoran.
- Deteksi YOLO saja belum cukup. Satu mobil yang parkir satu jam muncul di puluhan ribu frame, padahal hanya satu transaksi.
- Kendaraan kecil sering tertutup kendaraan besar, sehingga berisiko terhitung dua kali.

## 3. Tujuan dan ukuran keberhasilan

Target berikut adalah usulan awal tim, kecuali confidence 0,70 yang merupakan arahan pembina. Semua diukur pada video yang tidak dipakai saat pelatihan.

| Tujuan | Ukuran | Target |
|---|---|---|
| Jumlah sesi parkir akurat | Selisih jumlah sesi sistem dengan hitungan manual | Maksimal 10% |
| Jenis kendaraan benar | Precision dan recall per kelas | Dilaporkan per kelas; target ditetapkan setelah uji awal |
| Deteksi cukup yakin | Batas confidence deteksi | 0,70 atau lebih jika memungkinkan |
| Durasi akurat | Rata-rata selisih durasi dengan catatan manual | Maksimal 1 menit |
| Data dapat ditelusuri | Sesi selesai yang memiliki foto masuk dan keluar | Minimal 95% |

Catatan: confidence bukan akurasi. Menaikkan batas confidence mengurangi salah deteksi, tetapi dapat membuat lebih banyak kendaraan terlewat. Karena itu keduanya dilaporkan terpisah.

## 4. Ruang lingkup

### Termasuk

- Satu lokasi dan satu kamera untuk demo, dari video rekaman atau stream CCTV.
- Minimal 7 jenis kendaraan mengacu pada MKJI, dari sepeda motor sampai truk.
- Pencatatan sesi, perhitungan biaya, dashboard, input setoran, dan laporan harian.
- Seluruh sistem berjalan di komputer lokal.

### Tidak termasuk

- Pembacaan plat nomor.
- Pembayaran QRIS.
- Aplikasi Android atau iOS.
- Penetapan otomatis bahwa juru parkir melakukan kecurangan.

## 5. Pengguna

| Pengguna | Kebutuhan | Hak akses |
|---|---|---|
| Admin | Menyiapkan kamera, zona, jenis kendaraan, tarif, dan akun | Semua fitur |
| Pengawas | Memantau parkir, memeriksa bukti, mengisi setoran, mengunduh laporan | Dashboard, sesi, koreksi, setoran, laporan |
| AI Worker | Mengirim kejadian parkir dan foto | Hanya endpoint internal dengan API key |

## 6. Alur utama

1. AI Worker membaca video, mendeteksi kendaraan, dan memberi ID sementara.
2. Kendaraan yang diam di dalam zona dicatat di memori bersama satu foto.
3. Setelah lebih dari 2 menit, worker mengirim sesi baru ke backend. Jika pergi lebih cepat, data dan foto dibuang.
4. Selama parkir, worker menyimpan foto jelas terakhir.
5. Saat posisi terlihat kosong melewati batas waktu, worker menutup sesi dan mengirim foto keluar.
6. Backend memilih tarif, menghitung biaya, dan menyimpan hasilnya.
7. Pengawas mengisi setoran pada akhir shift.
8. Sistem menampilkan selisih dan status, lalu pengawas memeriksa sesi terkait.

## 7. Daftar fitur dan kriteria selesai

### Wajib

| Kode | Fitur | Dianggap selesai jika |
|---|---|---|
| F01 | Login dan hak akses | Pengguna tanpa login ditolak; pengawas tidak bisa mengubah tarif atau zona |
| F02 | Kelola kamera dan zona | Admin dapat menggambar poligon zona di atas gambar kamera dan menyimpannya |
| F03 | Kelola jenis kendaraan dan tarif | Tarif baru tidak mengubah biaya sesi lama |
| F04 | Deteksi jenis kendaraan | Minimal 7 jenis dikenali dan hasil uji per kelas tersedia |
| F05 | Pelacakan dan pencegah hitung ganda | Kendaraan yang tertutup lalu terlihat lagi di posisi hampir sama tetap menjadi satu sesi |
| F06 | Pencatatan sesi | Jam masuk, jam keluar, dan durasi tersimpan; kendaraan lewat tidak tercatat |
| F07 | Hitung biaya otomatis | Hasil sesuai aturan flat dan per jam pada bagian 8 |
| F08 | Dashboard ringkasan | Estimasi hari ini dan kendaraan yang sedang parkir tampil, diperbarui tiap 5–10 detik |
| F09 | Riwayat sesi | Dapat disaring menurut tanggal, zona, jenis, dan status |

### Pembeda

| Kode | Fitur | Dianggap selesai jika |
|---|---|---|
| F10 | Foto bukti | Foto masuk dan keluar dapat dibuka dari detail sesi oleh pengguna yang login |
| F11 | Tinjau dan koreksi | Setiap koreksi menyimpan nilai lama, nilai baru, alasan, pelaku, dan waktu |
| F12 | Input setoran | Pengawas dapat mengisi setoran per zona, tanggal, dan shift; data ganda ditolak |
| F13 | Rekonsiliasi | Estimasi, rentang, setoran, selisih, dan status tampil dalam satu layar |
| F14 | Laporan harian | Laporan dapat diunduh sebagai CSV |
| F15 | Status kamera | Kamera yang tidak mengirim tanda hidup selama 1 menit ditandai mati |

### Pengembangan berikutnya

- **F16** Baca plat nomor.
- **F17** Pembayaran QRIS.

## 8. Aturan bisnis

### Sumber waktu

- Waktu kejadian (masuk, keluar) berasal dari worker berdasarkan timestamp frame, bukan jam komputer saat data dikirim.
- Untuk video rekaman, waktu frame = waktu mulai rekaman + posisi frame di video. Waktu mulai rekaman diisi saat worker dijalankan.
- Backend tetap mencatat `created_at` sebagai waktu data diterima, sehingga keterlambatan kiriman dapat dilihat.
- Semua waktu disimpan di database sebagai `DATETIME` dalam UTC (sesi koneksi MySQL diatur `time_zone = '+00:00'`) dan dihitung serta ditampilkan dalam zona waktu Asia/Jakarta (WIB).

### Sesi parkir

- Kendaraan dianggap parkir jika diam di dalam zona lebih dari `zona.batas_parkir_detik` (awal 120 detik). Nilai ini perlu diuji dengan video lokasi.
- Jam masuk adalah saat kendaraan pertama terlihat diam di zona, bukan saat batas 2 menit tercapai.
- Jam keluar adalah saat kendaraan terakhir terlihat. Backend menolak jam keluar yang tidak lebih besar dari jam masuk.
- Jika ID hilang lalu kendaraan sejenis muncul di posisi hampir sama, sesi lama dilanjutkan.
- Jika posisi tertutup kendaraan lain, sesi tidak ditutup dan ditandai perlu ditinjau.
- Sesi hanya ditutup jika posisinya benar-benar terlihat kosong melewati `zona.batas_kosong_detik`.
- Sesi berstatus `berjalan` lebih lama dari `zona.durasi_maks_jam` (awal 12 jam) ditandai perlu ditinjau oleh job latar dengan alasan "durasi melebihi batas". Sesi tidak ditutup otomatis.
- Setiap sesi yang ditandai perlu ditinjau wajib menyimpan alasannya di `sesi_parkir.alasan_tinjau`.

### Shift

- Shift didefinisikan per zona di tabel `shift` dengan jam mulai dan jam selesai dalam WIB.
- Shift boleh melewati tengah malam (jam selesai lebih kecil dari jam mulai). Tanggal shift adalah tanggal pada jam mulai.
- Shift dalam satu zona tidak boleh bertumpuk. Backend memvalidasi ini saat shift dibuat atau diubah.
- Sesi masuk ke shift berdasarkan jam keluar. Sesi yang jam keluarnya tidak jatuh di shift mana pun ditampilkan sebagai peringatan di halaman ringkasan.

### Biaya

- Tarif berlaku per **zona dan jenis kendaraan**, dengan masa berlaku berupa waktu (`datetime` UTC), bukan tanggal.
- Tarif yang dipakai adalah tarif yang berlaku pada jam masuk.
- **Flat:** biaya sama dengan nominal tarif.
- **Per jam:** jumlah jam = durasi dalam menit dibagi 60, dibulatkan ke atas, minimal 1 jam. Contoh: 2 jam 10 menit dengan tarif Rp2.000 per jam menjadi 3 × Rp2.000 = Rp6.000.
- Biaya dihitung saat sesi ditutup dan disimpan di sesi. Kenaikan tarif tidak mengubah laporan lama.
- Jika tidak ada tarif yang berlaku pada jam masuk, sesi tetap ditutup dengan biaya kosong, lalu ditandai perlu ditinjau dengan alasan "tarif tidak ditemukan". Sesi ini tidak ikut dalam estimasi sampai diperbaiki.
- Jika koreksi mengubah jenis atau waktu pada sesi selesai, backend menghitung ulang biaya dalam transaksi yang sama, dan perubahan biaya ikut tercatat di audit log.
- Koreksi pada sesi yang masih berjalan hanya boleh mengubah jenis dan jam masuk. Biayanya dihitung saat sesi ditutup.
- Tarif progresif dan batas maksimum harian belum didukung. Keduanya ditambahkan jika pembina memintanya (lihat bagian 16).

### Setoran

- Setoran hanya boleh satu untuk setiap kombinasi zona, tanggal, dan shift.
- Pengawas hanya dapat mengisi setoran untuk zona yang ditugaskan kepadanya.
- Saat setoran disimpan, backend menyimpan **snapshot**: estimasi, margin, dan jumlah sesi pada saat itu. Snapshot tidak pernah berubah.
- Setoran dapat diubah oleh pengisinya atau admin dengan alasan wajib. Nilai lama dan baru tercatat di audit log.

### Rekonsiliasi

- Estimasi adalah jumlah biaya semua sesi berstatus `selesai` pada zona dan shift tersebut. Sesi `dibatalkan` dan sesi tanpa biaya tidak ikut.
- Rentang estimasi = estimasi ± `zona.margin_persen` (awal 10%), dibulatkan ke rupiah terdekat.

| Kondisi | Status |
|---|---|
| Setoran belum diisi | Menunggu setoran |
| Setoran di dalam rentang | Aman |
| Setoran di bawah batas bawah | Perlu dicek |
| Setoran di atas batas atas | Periksa data; kemungkinan ada kendaraan yang tidak terhitung |

- Layar rekonsiliasi menampilkan dua status: **status saat setoran** (dibanding snapshot) dan **status terkini** (dibanding estimasi sekarang). Jika keduanya berbeda karena ada koreksi setelah setoran diisi, layar menampilkan tanda "Berubah setelah setoran" beserta daftar koreksinya.
- Setelah setoran suatu shift diisi, koreksi sesi pada shift tersebut **hanya dapat dilakukan admin**. Ini mencegah orang yang sama mengubah angka pembanding dan angka yang dibandingkan.
- Jika ada downtime kamera yang beririsan dengan shift, layar rekonsiliasi menampilkan peringatan "Estimasi tidak lengkap" beserta total menit kamera mati.

Contoh dengan angka ilustrasi: estimasi Rp560.000 dengan margin 10% memberi rentang Rp504.000–Rp616.000. Setoran Rp400.000 berstatus “Perlu dicek” karena Rp104.000 di bawah batas bawah.

**Selisih bukan bukti kecurangan.** Penyebabnya bisa kesalahan model, kamera mati, atau pengendara yang tidak membayar. Keputusan tetap di tangan pengawas setelah memeriksa bukti.

### Status kamera

- Worker mengirim heartbeat setiap 15 detik, berisi status stream (`stream_ok`) dan FPS.
- Jika tidak ada heartbeat selama 60 detik, atau heartbeat melaporkan `stream_ok = false`, job latar membuka catatan di `kamera_downtime`. Catatan ditutup saat heartbeat normal diterima lagi.
- Penyebab downtime dibedakan: `worker_mati` (heartbeat berhenti) atau `stream_mati` (worker hidup tetapi video tidak terbaca).

## 9. Arsitektur dan teknologi

```mermaid
flowchart LR
  C[CCTV] -->|video| W[AI Worker<br/>YOLO + ByteTrack]
  W -->|kejadian + foto| B[Backend<br/>FastAPI]
  D[Dashboard<br/>React] -->|REST API| B
  B --> P[(MySQL / MariaDB)]
  B --> F[Folder foto]
```

| Komponen | Teknologi | Tanggung jawab |
|---|---|---|
| AI Worker | Python, OpenCV, YOLOv5, ByteTrack | Deteksi, pelacakan, zona, durasi diam, dan pengambilan foto |
| Backend | FastAPI, Pydantic, PyMySQL (tanpa ORM) | Login, validasi, penyimpanan, tarif, biaya, rekonsiliasi, dan laporan |
| Database | MySQL 8.0+ / MariaDB 10.4+ (XAMPP) | Data kamera, sesi, tarif, setoran, dan audit log |
| Dashboard | React | Tampilan untuk admin dan pengawas |
| Foto | Folder lokal | File foto; database hanya menyimpan path |

- AI Worker dan FastAPI berjalan sebagai **proses terpisah**, sehingga dashboard tetap terbuka saat worker berhenti.
- Worker hanya mengirim data saat ada kejadian, bukan setiap frame.
- Jika backend mati, worker menyimpan antrean di disk dan mengirim ulang. UUID sesi dari worker mencegah data ganda.
- Setelah restart, worker memuat kembali sesi yang masih berjalan.

## 10. Rancangan database

```mermaid
erDiagram
  kamera ||--o{ zona : ""
  kamera ||--o{ kamera_downtime : ""
  zona ||--o{ shift : ""
  zona ||--o{ tarif : ""
  zona ||--o{ sesi_parkir : ""
  zona ||--o{ setoran : ""
  zona ||--o{ pengawas_zona : ""
  users ||--o{ pengawas_zona : ""
  jenis_kendaraan ||--o{ tarif : ""
  jenis_kendaraan ||--o{ sesi_parkir : ""
  tarif |o--o{ sesi_parkir : ""
  shift ||--o{ setoran : ""
  users ||--o{ setoran : ""
  users ||--o{ audit_log : ""
  kamera {
    int id PK
    string nama
    string lokasi
    string url_stream
    string api_key_hash
    datetime terakhir_aktif
    datetime dihapus_pada
  }
  kamera_downtime {
    int id PK
    int kamera_id FK
    string penyebab
    datetime mulai
    datetime selesai
  }
  zona {
    int id PK
    int kamera_id FK
    string nama
    json poligon
    int batas_parkir_detik
    int batas_kosong_detik
    int durasi_maks_jam
    decimal margin_persen
    datetime dihapus_pada
  }
  shift {
    int id PK
    int zona_id FK
    string nama
    time jam_mulai
    time jam_selesai
    datetime dihapus_pada
  }
  jenis_kendaraan {
    int id PK
    string nama
    datetime dihapus_pada
  }
  tarif {
    int id PK
    int zona_id FK
    int jenis_id FK
    enum skema
    int nominal
    datetime berlaku_mulai
    datetime berlaku_sampai
  }
  sesi_parkir {
    char36 id PK
    int zona_id FK
    int jenis_id FK
    int tarif_id FK
    int track_id
    datetime waktu_masuk
    datetime waktu_keluar
    enum status
    boolean perlu_ditinjau
    string alasan_tinjau
    float confidence
    json posisi
    string foto_masuk
    string foto_keluar
    int biaya
    int version
  }
  setoran {
    int id PK
    int zona_id FK
    int shift_id FK
    int user_id FK
    date tanggal
    int nominal
    int estimasi_snapshot
    decimal margin_snapshot
    int jumlah_sesi_snapshot
  }
  audit_log {
    bigint id PK
    int user_id FK
    string entitas
    string entitas_id
    string aksi
    json sebelum
    json sesudah
    string alasan
    datetime waktu
  }
  users {
    int id PK
    string nama
    string email
    string password_hash
    enum role
    boolean aktif
  }
  pengawas_zona {
    int user_id PK
    int zona_id PK
  }
```

### Aturan umum

- Semua tabel memakai engine `InnoDB` dan charset `utf8mb4`, serta memiliki `created_at` dan `updated_at` (`DATETIME` UTC, diisi otomatis dengan `DEFAULT CURRENT_TIMESTAMP` dan `ON UPDATE CURRENT_TIMESTAMP`). Kolom ini tidak digambar di diagram agar tetap terbaca.
- Data master (`kamera`, `zona`, `shift`, `jenis_kendaraan`) memakai **soft delete** lewat `dihapus_pada`. Data yang sudah dipakai sesi atau setoran tidak boleh dihapus permanen.
- Uang disimpan sebagai bilangan bulat rupiah (`int`), tanpa desimal.
- Perubahan poligon zona tidak mengubah sesi lama, karena posisi kendaraan sudah tersimpan di `sesi_parkir.posisi`. Perubahannya tercatat di `audit_log`.

### Tipe enum

| Enum | Nilai |
|---|---|
| `status_sesi` | berjalan, selesai, dibatalkan |
| `skema_tarif` | flat, per_jam |
| `role_user` | admin, pengawas |

### Kolom penting

| Tabel.kolom | Keterangan |
|---|---|
| `kamera.api_key_hash` | Hash API key milik worker kamera ini. API key asli hanya ditampilkan sekali saat dibuat atau dirotasi |
| `kamera_downtime.penyebab` | `worker_mati` atau `stream_mati` |
| `kamera_downtime.selesai` | Kosong jika kamera masih mati |
| `zona.poligon` | Titik batas area parkir pada gambar kamera (JSON) |
| `zona.batas_parkir_detik` | Lama diam sebelum dianggap parkir; awalnya 120 |
| `zona.batas_kosong_detik` | Lama posisi kosong sebelum sesi ditutup; ditentukan lewat uji |
| `zona.durasi_maks_jam` | Batas sesi berjalan sebelum ditandai perlu ditinjau; awalnya 12 |
| `zona.margin_persen` | Margin kesalahan untuk rekonsiliasi; awalnya 10 |
| `shift.jam_selesai` | Boleh lebih kecil dari `jam_mulai` untuk shift yang melewati tengah malam |
| `tarif.berlaku_sampai` | Kosong jika tarif masih berlaku |
| `sesi_parkir.id` | UUID yang dibuat worker; kunci idempotensi |
| `sesi_parkir.track_id` | ID sementara dari tracker; bukan identitas utama karena bisa berubah |
| `sesi_parkir.alasan_tinjau` | Wajib diisi jika `perlu_ditinjau = true` |
| `sesi_parkir.waktu_keluar`, `foto_keluar`, `tarif_id`, `biaya` | Kosong selama kendaraan masih parkir |
| `sesi_parkir.version` | Naik setiap kali baris diubah; dipakai untuk optimistic locking |
| `setoran.*_snapshot` | Nilai estimasi, margin, dan jumlah sesi saat setoran pertama kali disimpan; tidak pernah diubah |
| `audit_log.entitas` | Nama tabel yang diubah, misalnya `sesi_parkir`, `setoran`, `tarif` |
| `audit_log.aksi` | `buat`, `ubah`, `hapus`, `koreksi`, `rotasi_api_key` |
| `audit_log.sebelum`, `sesudah` | Isi kolom yang berubah, dengan tipe data asli (JSON); termasuk biaya hasil hitung ulang |
| `users.aktif` | Pengguna nonaktif tidak bisa login, tetapi riwayatnya tetap ada |
| `pengawas_zona` | Zona yang boleh dilihat dan diisi setorannya oleh pengawas |

### Batasan di database

| Batasan | Implementasi |
|---|---|
| Satu setoran per zona, tanggal, dan shift | `UNIQUE (zona_id, tanggal, shift_id)` |
| Email unik | `UNIQUE (email)` pada `users` |
| Masa berlaku tarif tidak bertumpuk | Trigger `BEFORE INSERT` dan `BEFORE UPDATE` pada `tarif` (`SIGNAL SQLSTATE '45000'`) yang menolak irisan rentang `[berlaku_mulai, berlaku_sampai)` untuk `zona_id` dan `jenis_id` yang sama |
| Maksimal satu downtime terbuka per kamera | Kolom virtual `terbuka AS (IF(selesai IS NULL, 1, NULL))` dengan `UNIQUE (kamera_id, terbuka)` |
| Jam keluar setelah jam masuk | `CHECK (waktu_keluar IS NULL OR waktu_keluar > waktu_masuk)` |
| Sesi selesai punya jam keluar | `CHECK (status <> 'selesai' OR waktu_keluar IS NOT NULL)` |
| Alasan tinjau wajib | `CHECK (NOT perlu_ditinjau OR alasan_tinjau IS NOT NULL)` |
| Nominal tidak negatif | `CHECK (nominal >= 0)` pada `tarif` dan `setoran` |
| Margin wajar | `CHECK (margin_persen BETWEEN 0 AND 100)` |

Shift yang bertumpuk tidak dapat dicegah dengan constraint sederhana karena bisa melewati tengah malam, sehingga divalidasi di service backend.

### Index

| Index | Untuk |
|---|---|
| `sesi_parkir (zona_id, waktu_keluar)` | Estimasi per shift dan laporan harian |
| `sesi_parkir (zona_id, status)` | Halaman sedang parkir dan pemulihan worker |
| `sesi_parkir (perlu_ditinjau, waktu_masuk)` | Antrean perlu ditinjau |
| `sesi_parkir (waktu_masuk)` | Filter riwayat menurut tanggal |
| `audit_log (entitas, entitas_id)` | Riwayat koreksi pada detail sesi atau setoran |
| `kamera_downtime (kamera_id, mulai)` | Peringatan estimasi tidak lengkap |

## 11. Rancangan API

### Konvensi

- Semua endpoint memakai awalan `/api/v1`. Dokumentasi interaktif tersedia otomatis di `/docs` dari FastAPI.
- Body request dan respons memakai JSON, kecuali unggah foto (multipart) dan unduh laporan (CSV).
- Waktu memakai ISO 8601 dengan offset, misalnya `2026-12-28T08:15:04+07:00`. Uang berupa bilangan bulat rupiah.
- Daftar memakai pagination `?page=1&size=20` (maksimal 100) dan sorting `?urut=-waktu_masuk`. Respons daftar berbentuk:

```json
{ "items": [], "total": 0, "page": 1, "size": 20 }
```

- Semua error memakai format yang sama:

```json
{
  "error": {
    "kode": "SETORAN_SUDAH_ADA",
    "pesan": "Setoran untuk zona, tanggal, dan shift ini sudah diisi.",
    "detail": null
  }
}
```

| Kode HTTP | Dipakai untuk |
|---|---|
| 400 | Data tidak valid secara aturan bisnis, misalnya jam keluar sebelum jam masuk |
| 401 | Belum login, token kedaluwarsa, atau API key salah |
| 403 | Sudah login tetapi tidak berhak, misalnya pengawas mengubah tarif atau membuka zona yang bukan tugasnya |
| 404 | Data tidak ditemukan |
| 409 | Konflik: data ganda, versi tidak cocok, atau urutan kejadian salah |
| 422 | Format request salah (validasi Pydantic) |
| 429 | Terlalu banyak percobaan login |

### Autentikasi

- **Dashboard:** `POST /auth/login` mengembalikan access token JWT (HS256, rahasia dari `.env`) berumur 8 jam, sesuai satu shift. Token dikirim lewat header `Authorization: Bearer`. Tidak ada refresh token; pengguna login ulang setelah token habis.
- **Pembatasan login:** 5 kali gagal dalam 15 menit untuk kombinasi email dan IP yang sama menghasilkan 429.
- **Akun pertama:** admin pertama dibuat lewat perintah `python -m app.cli buat-admin`, bukan lewat endpoint publik.
- **AI Worker:** header `X-API-Key`. Setiap kamera punya API key sendiri. Backend menolak kiriman untuk zona yang bukan milik kamera pemilik API key tersebut.
- **Foto:** tag `<img>` tidak bisa mengirim header Bearer. Karena itu detail sesi mengembalikan URL foto bertanda tangan (signed URL) yang berlaku 5 menit, misalnya `/api/v1/foto/{token}`. URL ini tidak membutuhkan header dan tidak berlaku setelah kedaluwarsa.
- **CORS:** hanya mengizinkan origin dashboard yang diatur di `.env`.

### Endpoint internal untuk AI Worker

| Metode | Endpoint | Fungsi |
|---|---|---|
| GET | `/internal/kamera/{id}/konfigurasi` | Mengambil zona, poligon, dan batas waktu |
| GET | `/internal/kamera/{id}/sesi-berjalan` | Memulihkan sesi setelah restart |
| POST | `/internal/sesi` | Membuka sesi dan mengirim foto masuk |
| PATCH | `/internal/sesi/{id}` | Memperbarui posisi, track ID, atau tanda perlu ditinjau |
| POST | `/internal/sesi/{id}/selesai` | Menutup sesi, mengirim foto keluar, dan memicu hitung biaya |
| POST | `/internal/kamera/{id}/heartbeat` | Mengirim tanda hidup, status stream, dan FPS |

#### Idempotensi dan urutan kejadian

| Situasi | Respons backend |
|---|---|
| Buka sesi dengan ID baru | 201, sesi dibuat |
| Buka sesi dengan ID yang sudah ada | 200, data lama dikembalikan, tidak ada sesi baru |
| Tutup sesi yang sudah selesai dengan jam keluar sama | 200, tidak ada perubahan |
| Tutup sesi yang sudah selesai dengan jam keluar berbeda | 409 `SESI_SUDAH_SELESAI` |
| Tutup atau ubah sesi yang belum ada | 409 `SESI_BELUM_ADA` |

Worker mengirim antrean secara berurutan (FIFO). Jika menerima `SESI_BELUM_ADA`, worker mengirim ulang kejadian buka sesi terlebih dahulu, lalu mengulang kejadian yang gagal.

#### Contoh membuka sesi

Dikirim sebagai multipart/form-data: satu bagian JSON bernama `data` dan satu file JPEG bernama `foto` (maksimal 2 MB).

```json
{
  "id": "7d0f4c1e-52c4-4a55-9a53-0c0b6f1a2e11",
  "zona_id": 1,
  "jenis_id": 2,
  "track_id": 47,
  "waktu_masuk": "2026-12-28T08:15:04+07:00",
  "confidence": 0.86,
  "posisi": {"x1": 412, "y1": 230, "x2": 655, "y2": 398}
}
```

#### Contoh heartbeat

```json
{ "stream_ok": true, "fps": 12.5, "waktu": "2026-12-28T08:15:30+07:00" }
```

### Endpoint dashboard

Pengawas hanya melihat data zona yang ditugaskan kepadanya lewat `pengawas_zona`. Admin melihat semua zona.

| Metode | Endpoint | Fungsi | Akses |
|---|---|---|---|
| POST | `/auth/login` | Masuk dan menerima token | Publik |
| GET | `/auth/me` | Data pengguna yang sedang login dan zonanya | Semua peran |
| GET | `/health` | Status backend dan koneksi database | Publik |
| GET | `/dashboard/ringkasan?zona_id&tanggal&shift_id` | Estimasi, rentang, setoran, selisih, status, peringatan kamera dan sesi tanpa shift | Semua peran |
| GET | `/sesi?status&zona_id&jenis_id&perlu_ditinjau&dari&sampai&page&size&urut` | Riwayat dan kendaraan yang sedang parkir | Semua peran |
| GET | `/sesi/{id}` | Detail sesi, signed URL foto, dan riwayat koreksi | Semua peran |
| POST | `/sesi/{id}/koreksi` | Mengoreksi sesi | Semua peran; hanya admin jika setoran shift sudah diisi |
| GET | `/foto/{token}` | Mengambil foto lewat signed URL | Pemegang token yang masih berlaku |
| GET | `/setoran?zona_id&dari&sampai` | Daftar setoran | Semua peran |
| GET | `/setoran/{id}` | Detail setoran, snapshot, status saat setoran, status terkini, dan koreksi setelah setoran | Semua peran |
| POST | `/setoran` | Mengisi setoran dan menyimpan snapshot | Semua peran |
| PATCH | `/setoran/{id}` | Mengubah nominal setoran dengan alasan wajib | Pengisi atau admin |
| GET | `/laporan/harian?tanggal&zona_id` | Mengunduh CSV | Semua peran |
| GET | `/kamera/status` | Status kamera dan downtime terakhir | Semua peran |
| GET | `/audit-log?entitas&entitas_id&dari&sampai` | Riwayat semua perubahan | Admin |
| CRUD | `/kamera`, `/zona`, `/shift`, `/jenis-kendaraan`, `/tarif`, `/users` | Mengelola data master; `DELETE` berarti soft delete | Admin |
| POST | `/kamera/{id}/api-key` | Membuat atau merotasi API key worker | Admin |

#### Contoh koreksi sesi

```json
{
  "version": 3,
  "perubahan": { "jenis_id": 1, "waktu_keluar": "2026-12-28T10:05:00+07:00" },
  "alasan": "Mobil terbaca sebagai pikap; jam keluar dicek dari foto"
}
```

Jika `version` tidak sama dengan versi di database, backend membalas 409 `VERSI_TIDAK_COCOK` dan dashboard meminta pengguna memuat ulang data. Koreksi, hitung ulang biaya, dan pencatatan audit log berjalan dalam satu transaksi.

### Format laporan CSV

- Nama file: `laporan-{zona}-{tanggal}.csv`.
- Pemisah titik koma (`;`) dan diawali BOM UTF-8 agar langsung terbaca rapi di Excel berbahasa Indonesia.
- Kolom: `id_sesi; zona; shift; jenis; waktu_masuk; waktu_keluar; durasi_menit; skema_tarif; tarif; biaya; perlu_ditinjau; jumlah_koreksi`.
- Baris terakhir berisi total estimasi, setoran, selisih, dan status per shift.

### Struktur folder backend

```text
backend/
  app/
    main.py
    cli.py          perintah migrate & buat-admin
    core/           konfigurasi .env, keamanan, koneksi database, format error
    db/             runner migrasi SQL
    repositories/   query SQL mentah berparameter (PyMySQL)
    schemas/        validasi Pydantic
    routers/        auth, internal, sesi, setoran, laporan, foto, master, audit
    services/       tarif, biaya, shift, rekonsiliasi, foto, audit
    jobs/           cek heartbeat, tandai sesi macet, hapus foto lama
  db/migrations/    file migrasi SQL berurutan (NNNN_*.sql)
  tests/
  .env.example
```

## 12. Halaman dashboard

Pengawas hanya melihat zona yang ditugaskan kepadanya. Admin melihat semua zona. Menu yang tidak boleh diakses tidak ditampilkan, tetapi pembatasan utamanya tetap di backend.

| Halaman | Isi | Akses | Fitur |
|---|---|---|---|
| Login | Email dan password; pesan jika akun nonaktif atau terlalu banyak percobaan | Publik | F01 |
| Ringkasan | Pilihan zona, tanggal, dan shift; estimasi dan rentang, setoran, selisih, status; peringatan "Estimasi tidak lengkap" jika kamera mati; peringatan sesi tanpa shift; jumlah sesi perlu ditinjau | Semua peran | F08, F13, F15 |
| Sedang parkir | Daftar kendaraan berstatus berjalan per zona, jenis, jam masuk, dan durasi berjalan; diperbarui tiap 5–10 detik | Semua peran | F08 |
| Riwayat sesi | Tabel dengan filter tanggal, zona, jenis, status, dan perlu ditinjau; pagination | Semua peran | F09 |
| Detail sesi | Foto masuk dan keluar (signed URL), data sesi, biaya, alasan tinjau, riwayat koreksi dari audit log, dan form koreksi dengan alasan wajib. Form dikunci untuk pengawas jika setoran shift sudah diisi. Jika data berubah oleh orang lain, muncul pesan untuk memuat ulang | Semua peran; koreksi setelah setoran hanya admin | F10, F11 |
| Perlu ditinjau | Antrean sesi yang diragukan sistem beserta alasannya (tertutup kendaraan lain, durasi melebihi batas, tarif tidak ditemukan); tombol menuju detail sesi | Semua peran | F11 |
| Setoran | Form setoran per zona, tanggal, dan shift; daftar setoran; ubah nominal dengan alasan wajib | Semua peran; ubah hanya pengisi atau admin | F12 |
| Rekonsiliasi shift | Snapshot saat setoran (estimasi, rentang, status) berdampingan dengan estimasi dan status terkini; tanda "Berubah setelah setoran" beserta daftar koreksinya; total menit kamera mati pada shift tersebut | Semua peran | F13 |
| Laporan | Pilihan tanggal dan zona, ringkasan per shift, dan unduhan CSV. Grafik tren pendapatan, jam ramai, dan komposisi jenis bersifat opsional dan dikerjakan setelah F10–F15 selesai | Semua peran | F14 |
| Status kamera | Daftar kamera, status hidup atau mati, penyebab (`worker_mati` atau `stream_mati`), FPS terakhir, dan riwayat downtime | Semua peran | F15 |
| Pengaturan: kamera | Data kamera, buat atau rotasi API key (ditampilkan sekali), dan gambar poligon zona di atas gambar kamera | Admin | F02 |
| Pengaturan: zona dan shift | Batas parkir, batas kosong, durasi maksimum, margin, serta daftar shift dengan jam mulai dan selesai; peringatan jika shift bertumpuk | Admin | F02, F13 |
| Pengaturan: jenis dan tarif | Jenis kendaraan dan tarif per zona dengan masa berlaku; pesan jelas jika masa berlaku bertumpuk | Admin | F03 |
| Pengaturan: pengguna | Tambah, nonaktifkan, reset password, atur peran, dan tugaskan zona untuk pengawas | Admin | F01 |
| Audit log | Riwayat semua perubahan dengan filter entitas, pengguna, dan tanggal; hanya baca | Admin | F11 |

## 13. Kebutuhan nonfungsional

### Kinerja

- **Worker:** mengikuti laju video tanpa antrean frame yang terus bertambah. Frame boleh dilewati selama target akurasi tercapai.
- **Respons API:** halaman ringkasan dimuat maksimal 2 detik dan daftar sesi maksimal 1 detik di jaringan lokal, dengan 100.000 baris sesi di database.
- **Kapasitas foto:** dengan perkiraan 300 sesi per hari, 2 foto per sesi, dan 100 KB per foto, kebutuhan sekitar 60 MB per hari atau 1,8 GB untuk masa simpan 30 hari.

### Keamanan

- Password disimpan sebagai hash bcrypt.
- Dashboard memakai JWT berumur 8 jam; rahasia JWT disimpan di `.env`, bukan di kode.
- Setiap kamera memiliki API key sendiri yang disimpan sebagai hash dan dapat dirotasi admin.
- Login dibatasi 5 kali gagal per 15 menit untuk kombinasi email dan IP yang sama.
- Foto hanya dapat dibuka lewat signed URL yang berlaku 5 menit.
- CORS hanya mengizinkan origin dashboard.
- Hak akses diperiksa di backend, bukan hanya disembunyikan di tampilan.

### Integritas dan audit

- Aturan penting dijaga oleh constraint database (bagian 10), bukan hanya oleh kode aplikasi.
- Koreksi, hitung ulang biaya, dan pencatatan audit log berjalan dalam satu transaksi.
- Perubahan bersamaan dicegah dengan optimistic locking melalui `sesi_parkir.version`.
- Semua perubahan pada sesi, setoran, dan data master tercatat di `audit_log`.
- `audit_log` hanya dapat ditambah. Tidak ada endpoint untuk mengubah atau menghapusnya.

### Privasi

- Foto dapat memuat wajah dan plat nomor sehingga diperlakukan sebagai data pribadi sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi.
- Foto dihapus otomatis setelah masa simpan (usulan awal 30 hari), **kecuali** foto pada sesi yang masih perlu ditinjau atau pada shift berstatus "Perlu dicek" atau "Periksa data". Foto tersebut disimpan sampai statusnya selesai diperiksa.
- Saat foto dihapus, path di database dikosongkan dan penghapusannya tercatat di audit log.

### Waktu

- Disimpan sebagai `DATETIME` dalam UTC (sesi MySQL `time_zone = '+00:00'`) dan ditampilkan dalam WIB.
- Batas shift dan tanggal laporan dihitung dalam zona waktu Asia/Jakarta.

### Job latar

Job berjalan di dalam proses backend memakai APScheduler. Backend dijalankan sebagai satu instance agar job tidak berjalan ganda.

| Job | Jadwal | Fungsi |
|---|---|---|
| Cek heartbeat | Setiap 30 detik | Membuka dan menutup catatan `kamera_downtime` |
| Tandai sesi macet | Setiap 15 menit | Menandai sesi yang melewati `zona.durasi_maks_jam` |
| Hapus foto lama | Setiap hari pukul 02.00 WIB | Menghapus foto yang melewati masa simpan sesuai aturan privasi |

### Operasional

- **Pemasangan:** untuk pengembangan lokal memakai MySQL/MariaDB dari XAMPP; untuk server dapat dijalankan dengan Docker Compose. Data MySQL dan folder foto memakai volume agar tidak hilang saat container dibuat ulang.
- **Konfigurasi:** semua pengaturan lewat `.env`, dengan contoh di `.env.example`.
- **Migrasi:** perubahan skema hanya lewat file SQL berurutan di `backend/db/migrations/` yang dijalankan oleh `python -m app.cli migrate`.
- **Pemantauan:** endpoint `/health` memeriksa backend dan koneksi database. Log ditulis dalam format JSON berisi waktu, level, endpoint, pengguna, dan durasi request.
- **Cadangan:** `mysqldump` dan salinan folder foto dibuat setiap hari, disimpan 7 hari.

### Kualitas kode

- Pengujian memakai pytest dengan database MySQL/MariaDB uji (`smartparking_test`), bukan SQLite, agar constraint, trigger, dan enum ikut teruji.
- Cakupan uji pada folder `services/` minimal 80%.
- Setiap endpoint memiliki uji hak akses: tanpa login (401), peran salah (403), dan zona bukan tugasnya (403).

## 14. Rencana pengujian

| Yang diuji | Cara | Lolos jika |
|---|---|---|
| Jumlah sesi | Bandingkan dengan hitungan manual pada video uji | Selisih maksimal 10% |
| Kendaraan lewat | Video lalu lintas tanpa kendaraan parkir | Tidak ada sesi terbentuk |
| Berhenti sebentar | Kendaraan berhenti kurang dari 2 menit | Tidak ada sesi terbentuk |
| Tertutup kendaraan besar | Kendaraan tertutup lalu terlihat lagi | Tetap satu sesi |
| Motor rapat | Area dengan motor berdempetan | Hasil dilaporkan terpisah dari mobil |
| Hitung biaya | Uji durasi 1 jam, 1 jam 1 menit, dan 2 jam 10 menit pada tarif per jam | Terhitung 1, 2, dan 3 jam |
| Tarif naik | Ubah tarif setelah sesi selesai | Biaya lama tidak berubah |
| Kiriman ganda | Kirim sesi yang sama dua kali | Hanya satu baris di database |
| Backend mati | Matikan backend saat worker berjalan | Semua kejadian masuk setelah backend hidup |

## 15. Tahapan pengerjaan

| Tahap | Hasil | Syarat lanjut |
|---|---|---|
| 1. AI Worker | Deteksi, pelacakan, dan sesi dari video ke CSV | Berjalan dari awal sampai akhir video |
| 2. Uji hitungan | Perbandingan dengan hitungan manual | Selisih jumlah sesi maksimal 10% |
| 3. Backend | FastAPI, database, tarif, biaya, dan foto | Semua uji biaya dan kiriman ganda lolos |
| 4. Dashboard | F01–F03, F08, dan F09 | Pengawas dapat melihat sesi nyata dari worker |
| 5. Pembeda | F10–F15 | Satu shift dapat direkonsiliasi dari awal sampai akhir |
| 6. Serah terima | Demo, laporan uji, dan panduan pemasangan | Disetujui pembina KP |

Jika waktu terbatas, dahulukan F10, F12, dan F13 di antara fitur pembeda.

## 16. Risiko, asumsi, dan keputusan yang dibutuhkan

### Risiko

| Risiko | Penanganan |
|---|---|
| Motor rapat tertukar atau tidak terdeteksi | Uji paling awal, pertimbangkan sudut kamera lebih tinggi, tampilkan margin |
| Kendaraan kecil tertutup kendaraan besar | Pencocokan posisi, jangan langsung menutup sesi, tandai perlu ditinjau |
| Kamera mati sehingga estimasi terlalu rendah | Pantau status kamera dan tampilkan peringatan pada hari terkait |
| Juru parkir dituduh karena salah hitung | Tampilkan rentang, bukti foto, dan riwayat koreksi |
| Cakupan bertambah di tengah KP | Kunci F01–F09; permintaan baru masuk tahap berikutnya |

### Perlu dipastikan kepada pembina KP

| Pertanyaan | Asumsi sementara | Bagian terdampak |
|---|---|---|
| Tarif flat atau per jam? | Sistem mendukung keduanya | F03, F07 |
| Jenis kendaraan apa saja yang wajib dan berapa tarifnya? | Minimal 7 jenis sesuai MKJI | F03, F04 |
| Setoran per zona atau per juru parkir? | Per zona dan shift | F12, tabel setoran |
| Jam shift dan kapan pengendara membayar? | Sesi dihitung pada shift jam keluar | F13 |
| Bolehkah data setoran dipakai? | Boleh; jika tidak, demo memakai data contoh | F12, F13 |
| Berapa lama foto boleh disimpan? | 30 hari | F10 |
| Video rekaman atau CCTV langsung saat demo? | Video rekaman | AI Worker |
| Adakah stack standar perusahaan? | FastAPI, MySQL (XAMPP / MySQL 8), dan React | Semua komponen |
