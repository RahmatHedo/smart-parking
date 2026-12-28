"""Perintah baris: python -m app.cli <perintah>

  migrate                      jalankan migrasi SQL yang belum diterapkan
  buat-admin --nama --email    buat akun admin (password ditanyakan)
"""

import argparse
import getpass
import sys

import psycopg
from psycopg.rows import dict_row

from app.core.config import settings
from app.core.security import hash_password
from app.db.migrate import migrate
from app.repositories import audit_repo, user_repo


def cmd_migrate(_: argparse.Namespace) -> int:
    print(f"Migrasi ke {settings.DATABASE_URL.rsplit('@', 1)[-1]}")
    migrate(settings.DATABASE_URL)
    return 0


def cmd_buat_admin(args: argparse.Namespace) -> int:
    password = args.password or getpass.getpass("Password admin (min. 8 karakter): ")
    if not 8 <= len(password) <= 72:
        print("Password harus 8 sampai 72 karakter.", file=sys.stderr)
        return 1

    with psycopg.connect(settings.DATABASE_URL, autocommit=True, row_factory=dict_row) as conn:
        if user_repo.get_by_email(conn, args.email):
            print(f"Email {args.email} sudah terdaftar.", file=sys.stderr)
            return 1
        with conn.transaction():
            user = user_repo.create(conn, args.nama, args.email, hash_password(password), "admin")
            audit_repo.catat(
                conn,
                user_id=None,
                entitas="users",
                entitas_id=user["id"],
                aksi="buat",
                sesudah={"nama": user["nama"], "email": user["email"], "role": "admin"},
                alasan="dibuat lewat CLI buat-admin",
            )
    print(f"Admin dibuat: id={user['id']} email={user['email']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    sub = parser.add_subparsers(dest="perintah", required=True)

    sub.add_parser("migrate", help="jalankan migrasi database").set_defaults(func=cmd_migrate)

    p_admin = sub.add_parser("buat-admin", help="buat akun admin pertama")
    p_admin.add_argument("--nama", required=True)
    p_admin.add_argument("--email", required=True)
    p_admin.add_argument("--password", help="kosongkan agar ditanyakan secara tersembunyi")
    p_admin.set_defaults(func=cmd_buat_admin)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
