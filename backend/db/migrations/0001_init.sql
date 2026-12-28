-- 0001_init.sql
-- Skema awal sesuai PRD bagian 10.
-- Jangan ubah file ini setelah di-commit; buat file migrasi baru untuk perubahan.

CREATE EXTENSION IF NOT EXISTS btree_gist;

-- ---------- Enum ----------
CREATE TYPE status_sesi AS ENUM ('berjalan', 'selesai', 'dibatalkan');
CREATE TYPE skema_tarif AS ENUM ('flat', 'per_jam');
CREATE TYPE role_user AS ENUM ('admin', 'pengawas');
CREATE TYPE penyebab_downtime AS ENUM ('worker_mati', 'stream_mati');

-- ---------- updated_at otomatis ----------
CREATE FUNCTION set_updated_at() RETURNS trigger AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ---------- users ----------
CREATE TABLE users (
  id            serial PRIMARY KEY,
  nama          text NOT NULL,
  email         text NOT NULL UNIQUE CHECK (email = lower(email)),
  password_hash text NOT NULL,
  role          role_user NOT NULL,
  aktif         boolean NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now()
);

-- ---------- kamera ----------
CREATE TABLE kamera (
  id             serial PRIMARY KEY,
  nama           text NOT NULL,
  lokasi         text,
  url_stream     text,
  api_key_hash   text UNIQUE,
  terakhir_aktif timestamptz,
  dihapus_pada   timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE kamera_downtime (
  id         serial PRIMARY KEY,
  kamera_id  int NOT NULL REFERENCES kamera(id),
  penyebab   penyebab_downtime NOT NULL,
  mulai      timestamptz NOT NULL,
  selesai    timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (selesai IS NULL OR selesai > mulai)
);
-- Hanya boleh ada satu downtime terbuka per kamera.
CREATE UNIQUE INDEX kamera_downtime_satu_terbuka ON kamera_downtime (kamera_id) WHERE selesai IS NULL;
CREATE INDEX kamera_downtime_kamera_mulai ON kamera_downtime (kamera_id, mulai);

-- ---------- zona & shift ----------
CREATE TABLE zona (
  id                 serial PRIMARY KEY,
  kamera_id          int NOT NULL REFERENCES kamera(id),
  nama               text NOT NULL,
  poligon            jsonb NOT NULL,
  batas_parkir_detik int NOT NULL DEFAULT 120 CHECK (batas_parkir_detik > 0),
  batas_kosong_detik int NOT NULL DEFAULT 60 CHECK (batas_kosong_detik > 0),
  durasi_maks_jam    int NOT NULL DEFAULT 12 CHECK (durasi_maks_jam > 0),
  margin_persen      numeric(5,2) NOT NULL DEFAULT 10 CHECK (margin_persen BETWEEN 0 AND 100),
  dihapus_pada       timestamptz,
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE shift (
  id           serial PRIMARY KEY,
  zona_id      int NOT NULL REFERENCES zona(id),
  nama         text NOT NULL,
  jam_mulai    time NOT NULL,
  jam_selesai  time NOT NULL,
  dihapus_pada timestamptz,
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now(),
  -- jam_selesai < jam_mulai berarti shift melewati tengah malam.
  CHECK (jam_mulai <> jam_selesai)
);

CREATE TABLE pengawas_zona (
  user_id    int NOT NULL REFERENCES users(id),
  zona_id    int NOT NULL REFERENCES zona(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, zona_id)
);

-- ---------- jenis kendaraan & tarif ----------
CREATE TABLE jenis_kendaraan (
  id           serial PRIMARY KEY,
  nama         text NOT NULL UNIQUE,
  dihapus_pada timestamptz,
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE tarif (
  id             serial PRIMARY KEY,
  zona_id        int NOT NULL REFERENCES zona(id),
  jenis_id       int NOT NULL REFERENCES jenis_kendaraan(id),
  skema          skema_tarif NOT NULL,
  nominal        int NOT NULL CHECK (nominal >= 0),
  berlaku_mulai  timestamptz NOT NULL,
  berlaku_sampai timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now(),
  CHECK (berlaku_sampai IS NULL OR berlaku_sampai > berlaku_mulai),
  -- Masa berlaku tarif untuk zona + jenis yang sama tidak boleh bertumpuk.
  CONSTRAINT tarif_tidak_bertumpuk EXCLUDE USING gist (
    zona_id WITH =,
    jenis_id WITH =,
    tstzrange(berlaku_mulai, berlaku_sampai, '[)') WITH &&
  )
);

-- ---------- sesi parkir ----------
CREATE TABLE sesi_parkir (
  id             uuid PRIMARY KEY,
  zona_id        int NOT NULL REFERENCES zona(id),
  jenis_id       int NOT NULL REFERENCES jenis_kendaraan(id),
  tarif_id       int REFERENCES tarif(id),
  track_id       int,
  waktu_masuk    timestamptz NOT NULL,
  waktu_keluar   timestamptz,
  status         status_sesi NOT NULL DEFAULT 'berjalan',
  perlu_ditinjau boolean NOT NULL DEFAULT false,
  alasan_tinjau  text,
  confidence     real CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
  posisi         jsonb,
  foto_masuk     text,
  foto_keluar    text,
  biaya          int CHECK (biaya IS NULL OR biaya >= 0),
  version        int NOT NULL DEFAULT 1,
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now(),
  CHECK (waktu_keluar IS NULL OR waktu_keluar > waktu_masuk),
  CHECK (status <> 'selesai' OR waktu_keluar IS NOT NULL),
  CHECK (NOT perlu_ditinjau OR alasan_tinjau IS NOT NULL)
);
CREATE INDEX sesi_zona_keluar ON sesi_parkir (zona_id, waktu_keluar);
CREATE INDEX sesi_berjalan ON sesi_parkir (zona_id) WHERE status = 'berjalan';
CREATE INDEX sesi_perlu_ditinjau ON sesi_parkir (perlu_ditinjau) WHERE perlu_ditinjau;
CREATE INDEX sesi_waktu_masuk ON sesi_parkir (waktu_masuk);

-- ---------- setoran ----------
CREATE TABLE setoran (
  id                   serial PRIMARY KEY,
  zona_id              int NOT NULL REFERENCES zona(id),
  shift_id             int NOT NULL REFERENCES shift(id),
  user_id              int NOT NULL REFERENCES users(id),
  tanggal              date NOT NULL,
  nominal              int NOT NULL CHECK (nominal >= 0),
  estimasi_snapshot    int NOT NULL CHECK (estimasi_snapshot >= 0),
  margin_snapshot      numeric(5,2) NOT NULL,
  jumlah_sesi_snapshot int NOT NULL CHECK (jumlah_sesi_snapshot >= 0),
  created_at           timestamptz NOT NULL DEFAULT now(),
  updated_at           timestamptz NOT NULL DEFAULT now(),
  UNIQUE (zona_id, tanggal, shift_id)
);

-- ---------- audit log (hanya boleh ditambah) ----------
CREATE TABLE audit_log (
  id         bigserial PRIMARY KEY,
  user_id    int REFERENCES users(id),   -- NULL jika dilakukan sistem/job
  entitas    text NOT NULL,
  entitas_id text NOT NULL,
  aksi       text NOT NULL,
  sebelum    jsonb,
  sesudah    jsonb,
  alasan     text,
  waktu      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_entitas ON audit_log (entitas, entitas_id);

CREATE FUNCTION tolak_ubah_audit() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'audit_log hanya boleh ditambah, tidak boleh diubah atau dihapus';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER audit_log_append_only
  BEFORE UPDATE OR DELETE ON audit_log
  FOR EACH ROW EXECUTE FUNCTION tolak_ubah_audit();

-- ---------- trigger updated_at ----------
CREATE TRIGGER users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER kamera_updated_at BEFORE UPDATE ON kamera FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER kamera_downtime_updated_at BEFORE UPDATE ON kamera_downtime FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER zona_updated_at BEFORE UPDATE ON zona FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER shift_updated_at BEFORE UPDATE ON shift FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER jenis_kendaraan_updated_at BEFORE UPDATE ON jenis_kendaraan FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER tarif_updated_at BEFORE UPDATE ON tarif FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER sesi_parkir_updated_at BEFORE UPDATE ON sesi_parkir FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER setoran_updated_at BEFORE UPDATE ON setoran FOR EACH ROW EXECUTE FUNCTION set_updated_at();
