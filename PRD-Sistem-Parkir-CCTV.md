# PRD Sistem Parkir Pintar Berbasis CCTV

Product Requirements Document · Versi 1.0 (draf) · 28 Desember 2026 · Tim Kerja Praktik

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

### Sesi parkir

- Kendaraan dianggap parkir jika diam di dalam zona lebih dari 2 menit. Nilai ini dapat diatur per zona dan perlu diuji dengan video lokasi.
- Jam masuk adalah saat kendaraan pertama terlihat diam di zona, bukan saat batas 2 menit tercapai.
- Jam keluar adalah saat kendaraan terakhir terlihat.
- Jika ID hilang lalu kendaraan sejenis muncul di posisi hampir sama, sesi lama dilanjutkan.
- Jika posisi tertutup kendaraan lain, sesi tidak ditutup dan ditandai perlu ditinjau.
- Sesi hanya ditutup jika posisinya benar-benar terlihat kosong melewati batas waktu.

### Biaya

- **Flat:** biaya sama dengan nominal tarif.
- **Per jam:** durasi dibulatkan ke atas lalu dikali nominal. Contoh: 2 jam 10 menit dengan tarif Rp2.000 per jam menjadi 3 × Rp2.000 = Rp6.000.
- Tarif yang dipakai adalah tarif yang berlaku pada jam masuk.
- Biaya disimpan di sesi. Kenaikan tarif tidak mengubah laporan lama.
- Jika koreksi mengubah jenis atau waktu, backend menghitung ulang biaya dan mencatat perubahannya.

### Rekonsiliasi

- Estimasi adalah jumlah biaya semua sesi selesai pada zona dan shift tersebut. Sesi masuk ke shift berdasarkan jam keluar.
- Rentang estimasi memakai margin kesalahan hasil pengujian, dengan nilai awal 10%.

| Kondisi | Status |
|---|---|
| Setoran belum diisi | Menunggu setoran |
| Setoran di dalam rentang | Aman |
| Setoran di bawah batas bawah | Perlu dicek |
| Setoran di atas batas atas | Periksa data; kemungkinan ada kendaraan yang tidak terhitung |

Contoh dengan angka ilustrasi: estimasi Rp560.000 dengan margin 10% memberi rentang Rp504.000–Rp616.000. Setoran Rp400.000 berstatus “Perlu dicek” karena Rp104.000 di bawah batas bawah.

**Selisih bukan bukti kecurangan.** Penyebabnya bisa kesalahan model, kamera mati, atau pengendara yang tidak membayar. Keputusan tetap di tangan pengawas setelah memeriksa bukti.

## 9. Arsitektur dan teknologi

```mermaid
flowchart LR
  C[CCTV] -->|video| W[AI Worker<br/>YOLO + ByteTrack]
  W -->|kejadian + foto| B[Backend<br/>FastAPI]
  D[Dashboard<br/>React] -->|REST API| B
  B --> P[(PostgreSQL)]
  B --> F[Folder foto]
```

| Komponen | Teknologi | Tanggung jawab |
|---|---|---|
| AI Worker | Python, OpenCV, YOLOv5, ByteTrack | Deteksi, pelacakan, zona, durasi diam, dan pengambilan foto |
| Backend | FastAPI, Pydantic, SQLAlchemy, Alembic | Login, validasi, penyimpanan, tarif, biaya, rekonsiliasi, dan laporan |
| Database | PostgreSQL | Data kamera, sesi, tarif, setoran, dan koreksi |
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
  zona ||--o{ sesi_parkir : ""
  zona ||--o{ setoran : ""
  jenis_kendaraan ||--o{ tarif : ""
  jenis_kendaraan ||--o{ sesi_parkir : ""
  tarif |o--o{ sesi_parkir : ""
  sesi_parkir ||--o{ koreksi : ""
  users ||--o{ setoran : ""
  users ||--o{ koreksi : ""
  kamera {
    int id PK
    string nama
    string lokasi
    string url_stream
    timestamp terakhir_aktif
  }
  zona {
    int id PK
    int kamera_id FK
    string nama
    jsonb poligon
    int batas_parkir_detik
    int batas_kosong_detik
    float margin_persen
  }
  jenis_kendaraan {
    int id PK
    string nama
  }
  tarif {
    int id PK
    int jenis_id FK
    string skema
    int nominal
    date berlaku_mulai
    date berlaku_sampai
  }
  sesi_parkir {
    uuid id PK
    int zona_id FK
    int jenis_id FK
    int tarif_id FK
    int track_id
    timestamp waktu_masuk
    timestamp waktu_keluar
    string status
    boolean perlu_ditinjau
    float confidence
    jsonb posisi
    string foto_masuk
    string foto_keluar
    int biaya
  }
  setoran {
    int id PK
    int zona_id FK
    int user_id FK
    date tanggal
    string shift
    int nominal
  }
  koreksi {
    int id PK
    uuid sesi_id FK
    int user_id FK
    string kolom
    string nilai_lama
    string nilai_baru
    string alasan
    timestamp waktu
  }
  users {
    int id PK
    string nama
    string email
    string password_hash
    string role
  }
```

### Kolom penting

| Tabel.kolom | Keterangan |
|---|---|
| `zona.poligon` | Titik batas area parkir pada gambar kamera (JSONB) |
| `zona.batas_parkir_detik` | Lama diam sebelum dianggap parkir; awalnya 120 |
| `zona.batas_kosong_detik` | Lama posisi kosong sebelum sesi ditutup; ditentukan lewat uji |
| `zona.margin_persen` | Margin kesalahan untuk rekonsiliasi; awalnya 10 |
| `tarif.skema` | flat atau per_jam |
| `tarif.berlaku_sampai` | Kosong jika tarif masih berlaku; masa berlaku tarif satu jenis tidak boleh bertumpuk |
| `sesi_parkir.id` | UUID yang dibuat worker |
| `sesi_parkir.track_id` | ID sementara dari tracker; bukan identitas utama karena bisa berubah |
| `sesi_parkir.status` | berjalan, selesai, atau dibatalkan |
| `sesi_parkir.waktu_keluar`, `foto_keluar`, `tarif_id`, `biaya` | Kosong selama kendaraan masih parkir |
| `setoran.nominal` | Uang yang disetor dalam rupiah, bilangan bulat |
| `users.role` | admin atau pengawas |

Batasan unik: setoran hanya boleh satu untuk setiap kombinasi zona, tanggal, dan shift.

## 11. Rancangan API

Semua endpoint memakai awalan `/api/v1`. Dokumentasi interaktif tersedia otomatis di `/docs` dari FastAPI.

### Endpoint internal untuk AI Worker

| Metode | Endpoint | Fungsi |
|---|---|---|
| GET | `/internal/kamera/{id}/konfigurasi` | Mengambil zona dan batas waktu |
| GET | `/internal/kamera/{id}/sesi-berjalan` | Memulihkan sesi setelah restart |
| POST | `/internal/sesi` | Membuka sesi dan mengirim foto masuk |
| PATCH | `/internal/sesi/{id}` | Memperbarui posisi, track ID, atau tanda perlu ditinjau |
| PATCH | `/internal/sesi/{id}/selesai` | Menutup sesi, mengirim foto keluar, memicu hitung biaya |
| POST | `/internal/kamera/{id}/heartbeat` | Mengirim tanda kamera hidup |

### Endpoint dashboard

| Metode | Endpoint | Fungsi | Akses |
|---|---|---|---|
| POST | `/auth/login` | Masuk dan menerima token | Publik |
| GET | `/dashboard/ringkasan` | Estimasi, rentang, setoran, selisih, status | Semua peran |
| GET | `/sesi` | Riwayat dan kendaraan yang sedang parkir | Semua peran |
| GET | `/sesi/{id}` | Detail sesi dan riwayat koreksi | Semua peran |
| GET | `/sesi/{id}/foto/{jenis}` | Foto masuk atau keluar | Semua peran |
| POST | `/sesi/{id}/koreksi` | Mengoreksi sesi | Semua peran |
| GET, POST | `/setoran` | Melihat dan mengisi setoran | Semua peran |
| GET | `/laporan/harian` | Mengunduh CSV | Semua peran |
| CRUD | `/kamera`, `/zona`, `/jenis-kendaraan`, `/tarif`, `/users` | Mengelola data master | Admin |

### Contoh membuka sesi

Dikirim sebagai multipart/form-data: satu bagian JSON bernama data dan satu file bernama foto.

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

Respons 201 jika sesi baru dibuat. Jika ID yang sama dikirim ulang, backend membalas 200 dengan data yang sudah ada dan tidak membuat sesi baru.

### Struktur folder backend

```text
backend/
  app/
    main.py
    core/       konfigurasi, keamanan, koneksi database
    models/     tabel SQLAlchemy
    schemas/    validasi Pydantic
    routers/    auth, internal, sesi, setoran, laporan, master
    services/   tarif, biaya, rekonsiliasi, foto
  alembic/      migrasi database
  tests/
```

## 12. Halaman dashboard

| Halaman | Isi |
|---|---|
| Ringkasan | Estimasi dan rentang, setoran, selisih, status, serta kondisi kamera |
| Sedang parkir | Daftar kendaraan per zona, jenis, jam masuk, dan durasi |
| Riwayat sesi | Tabel dengan filter; detail menampilkan foto dan koreksi |
| Perlu ditinjau | Antrean sesi yang diragukan sistem |
| Setoran | Form setoran dan hasil perbandingan per shift |
| Laporan | Tren pendapatan, jam ramai, komposisi jenis, dan unduhan CSV |
| Pengaturan | Kamera, zona, jenis kendaraan, tarif, dan akun; khusus admin |

## 13. Kebutuhan nonfungsional

- **Kinerja:** worker mengikuti laju video tanpa antrean frame yang terus bertambah. Frame boleh dilewati selama target akurasi tercapai.
- **Respons:** halaman ringkasan dimuat maksimal 2 detik di jaringan lokal.
- **Keamanan:** password disimpan sebagai hash, dashboard memakai token, dan worker memakai API key terpisah.
- **Privasi:** foto hanya dapat dibuka setelah login dan dihapus otomatis setelah masa simpan. Usulan awal 30 hari.
- **Waktu:** disimpan dengan zona waktu dan ditampilkan dalam WIB.
- **Pemasangan:** backend dan database dapat dijalankan dengan Docker Compose.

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
| Adakah stack standar perusahaan? | FastAPI, PostgreSQL, dan React | Semua komponen |
