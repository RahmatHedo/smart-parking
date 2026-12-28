-- 0001_init.sql
-- Skema awal MySQL 8.0+ / MariaDB 10.4+ (XAMPP) sesuai PRD bagian 10.
-- Semua kolom DATETIME disimpan dalam UTC (koneksi memakai time_zone = '+00:00').
-- Jangan ubah file ini setelah di-merge ke main; buat file migrasi baru untuk perubahan.

CREATE TABLE users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  nama          VARCHAR(150) NOT NULL,
  email         VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('admin', 'pengawas') NOT NULL,
  aktif         BOOLEAN NOT NULL DEFAULT TRUE,
  created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY users_email_unik (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE kamera (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  nama           VARCHAR(150) NOT NULL,
  lokasi         VARCHAR(255) NULL,
  url_stream     TEXT NULL,
  api_key_hash   CHAR(64) NULL,
  terakhir_aktif DATETIME NULL,
  dihapus_pada   DATETIME NULL,
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY kamera_api_key_unik (api_key_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE kamera_downtime (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  kamera_id  INT NOT NULL,
  penyebab   ENUM('worker_mati', 'stream_mati') NOT NULL,
  mulai      DATETIME NOT NULL,
  selesai    DATETIME NULL,
  terbuka    TINYINT GENERATED ALWAYS AS (CASE WHEN selesai IS NULL THEN 1 ELSE NULL END) VIRTUAL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_downtime_kamera FOREIGN KEY (kamera_id) REFERENCES kamera(id),
  CONSTRAINT chk_downtime_urutan CHECK (selesai IS NULL OR selesai > mulai),
  UNIQUE KEY kamera_downtime_satu_terbuka (kamera_id, terbuka),
  KEY kamera_downtime_kamera_mulai (kamera_id, mulai)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE zona (
  id                 INT AUTO_INCREMENT PRIMARY KEY,
  kamera_id          INT NOT NULL,
  nama               VARCHAR(150) NOT NULL,
  poligon            JSON NOT NULL,
  batas_parkir_detik INT NOT NULL DEFAULT 120,
  batas_kosong_detik INT NOT NULL DEFAULT 60,
  durasi_maks_jam    INT NOT NULL DEFAULT 12,
  margin_persen      DECIMAL(5,2) NOT NULL DEFAULT 10.00,
  dihapus_pada       DATETIME NULL,
  created_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_zona_kamera FOREIGN KEY (kamera_id) REFERENCES kamera(id),
  CONSTRAINT chk_zona_batas_parkir CHECK (batas_parkir_detik > 0),
  CONSTRAINT chk_zona_batas_kosong CHECK (batas_kosong_detik > 0),
  CONSTRAINT chk_zona_durasi_maks CHECK (durasi_maks_jam > 0),
  CONSTRAINT chk_zona_margin CHECK (margin_persen BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE shift (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  zona_id      INT NOT NULL,
  nama         VARCHAR(100) NOT NULL,
  jam_mulai    TIME NOT NULL,
  jam_selesai  TIME NOT NULL,
  dihapus_pada DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_shift_zona FOREIGN KEY (zona_id) REFERENCES zona(id),
  -- jam_selesai < jam_mulai berarti shift melewati tengah malam
  CONSTRAINT chk_shift_jam_beda CHECK (jam_mulai <> jam_selesai)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE pengawas_zona (
  user_id    INT NOT NULL,
  zona_id    INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, zona_id),
  CONSTRAINT fk_pz_user FOREIGN KEY (user_id) REFERENCES users(id),
  CONSTRAINT fk_pz_zona FOREIGN KEY (zona_id) REFERENCES zona(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE jenis_kendaraan (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  nama         VARCHAR(100) NOT NULL,
  dihapus_pada DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY jenis_nama_unik (nama)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE tarif (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  zona_id        INT NOT NULL,
  jenis_id       INT NOT NULL,
  skema          ENUM('flat', 'per_jam') NOT NULL,
  nominal        INT NOT NULL,
  berlaku_mulai  DATETIME NOT NULL,
  berlaku_sampai DATETIME NULL,
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_tarif_zona FOREIGN KEY (zona_id) REFERENCES zona(id),
  CONSTRAINT fk_tarif_jenis FOREIGN KEY (jenis_id) REFERENCES jenis_kendaraan(id),
  CONSTRAINT chk_tarif_nominal CHECK (nominal >= 0),
  CONSTRAINT chk_tarif_periode CHECK (berlaku_sampai IS NULL OR berlaku_sampai > berlaku_mulai),
  KEY tarif_zona_jenis_mulai (zona_id, jenis_id, berlaku_mulai)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TRIGGER tarif_anti_bertumpuk_insert
BEFORE INSERT ON tarif
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM tarif t
    WHERE t.zona_id = NEW.zona_id
      AND t.jenis_id = NEW.jenis_id
      AND NEW.berlaku_mulai < COALESCE(t.berlaku_sampai, '9999-12-31 23:59:59')
      AND COALESCE(NEW.berlaku_sampai, '9999-12-31 23:59:59') > t.berlaku_mulai
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'TARIF_BERTUMPUK: Masa berlaku tarif bertumpuk untuk zona dan jenis ini';
  END IF;
END;

-- //@SPLIT

CREATE TRIGGER tarif_anti_bertumpuk_update
BEFORE UPDATE ON tarif
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM tarif t
    WHERE t.zona_id = NEW.zona_id
      AND t.jenis_id = NEW.jenis_id
      AND t.id <> NEW.id
      AND NEW.berlaku_mulai < COALESCE(t.berlaku_sampai, '9999-12-31 23:59:59')
      AND COALESCE(NEW.berlaku_sampai, '9999-12-31 23:59:59') > t.berlaku_mulai
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'TARIF_BERTUMPUK: Masa berlaku tarif bertumpuk untuk zona dan jenis ini';
  END IF;
END;

-- //@SPLIT

CREATE TABLE sesi_parkir (
  id             CHAR(36) PRIMARY KEY,
  zona_id        INT NOT NULL,
  jenis_id       INT NOT NULL,
  tarif_id       INT NULL,
  track_id       INT NULL,
  waktu_masuk    DATETIME NOT NULL,
  waktu_keluar   DATETIME NULL,
  status         ENUM('berjalan', 'selesai', 'dibatalkan') NOT NULL DEFAULT 'berjalan',
  perlu_ditinjau BOOLEAN NOT NULL DEFAULT FALSE,
  alasan_tinjau  TEXT NULL,
  confidence     FLOAT NULL,
  posisi         JSON NULL,
  foto_masuk     VARCHAR(500) NULL,
  foto_keluar    VARCHAR(500) NULL,
  biaya          INT NULL,
  version        INT NOT NULL DEFAULT 1,
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_sesi_zona FOREIGN KEY (zona_id) REFERENCES zona(id),
  CONSTRAINT fk_sesi_jenis FOREIGN KEY (jenis_id) REFERENCES jenis_kendaraan(id),
  CONSTRAINT fk_sesi_tarif FOREIGN KEY (tarif_id) REFERENCES tarif(id),
  CONSTRAINT chk_sesi_confidence CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  CONSTRAINT chk_sesi_biaya CHECK (biaya IS NULL OR biaya >= 0),
  CONSTRAINT chk_sesi_waktu CHECK (waktu_keluar IS NULL OR waktu_keluar > waktu_masuk),
  CONSTRAINT chk_sesi_selesai CHECK (status <> 'selesai' OR waktu_keluar IS NOT NULL),
  CONSTRAINT chk_sesi_tinjau CHECK (NOT perlu_ditinjau OR alasan_tinjau IS NOT NULL),
  KEY sesi_zona_keluar (zona_id, waktu_keluar),
  KEY sesi_zona_status (zona_id, status),
  KEY sesi_perlu_ditinjau (perlu_ditinjau, waktu_masuk),
  KEY sesi_waktu_masuk (waktu_masuk)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE setoran (
  id                   INT AUTO_INCREMENT PRIMARY KEY,
  zona_id              INT NOT NULL,
  shift_id             INT NOT NULL,
  user_id              INT NOT NULL,
  tanggal              DATE NOT NULL,
  nominal              INT NOT NULL,
  estimasi_snapshot    INT NOT NULL,
  margin_snapshot      DECIMAL(5,2) NOT NULL,
  jumlah_sesi_snapshot INT NOT NULL,
  created_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_setoran_zona FOREIGN KEY (zona_id) REFERENCES zona(id),
  CONSTRAINT fk_setoran_shift FOREIGN KEY (shift_id) REFERENCES shift(id),
  CONSTRAINT fk_setoran_user FOREIGN KEY (user_id) REFERENCES users(id),
  CONSTRAINT chk_setoran_nominal CHECK (nominal >= 0),
  CONSTRAINT chk_setoran_estimasi CHECK (estimasi_snapshot >= 0),
  CONSTRAINT chk_setoran_jumlah CHECK (jumlah_sesi_snapshot >= 0),
  UNIQUE KEY setoran_zona_tanggal_shift_unik (zona_id, tanggal, shift_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TABLE audit_log (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id    INT NULL,
  entitas    VARCHAR(64) NOT NULL,
  entitas_id VARCHAR(64) NOT NULL,
  aksi       VARCHAR(64) NOT NULL,
  sebelum    JSON NULL,
  sesudah    JSON NULL,
  alasan     TEXT NULL,
  waktu      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id),
  KEY audit_entitas (entitas, entitas_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- //@SPLIT

CREATE TRIGGER audit_log_tolak_update
BEFORE UPDATE ON audit_log
FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000'
    SET MESSAGE_TEXT = 'audit_log hanya boleh ditambah, tidak boleh diubah atau dihapus';
END;

-- //@SPLIT

CREATE TRIGGER audit_log_tolak_delete
BEFORE DELETE ON audit_log
FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000'
    SET MESSAGE_TEXT = 'audit_log hanya boleh ditambah, tidak boleh diubah atau dihapus';
END;
