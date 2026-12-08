import getpass
import json
import os
import sys

from app import TEACHERS_FILE, hash_password, load_teacher_credentials


def main():
    username = input("Teacher username: ").strip()
    if not username:
        print("Username cannot be empty.", file=sys.stderr)
        return 1

    credentials = load_teacher_credentials()
    if username in credentials:
        print(f"Teacher account {username!r} already exists.", file=sys.stderr)
        return 1

    password = getpass.getpass("Teacher password: ")
    if not password:
        print("Password cannot be empty.", file=sys.stderr)
        return 1
    if password != getpass.getpass("Confirm password: "):
        print("Passwords do not match.", file=sys.stderr)
        return 1

    salt, password_hash = hash_password(password)
    credentials[username] = {"salt": salt, "password_hash": password_hash}

    TEACHERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with TEACHERS_FILE.open("w", encoding="utf-8") as file:
        json.dump(credentials, file, indent=2)
        file.write("\n")
    if os.name == "posix":
        TEACHERS_FILE.chmod(0o600)

    print(f"Teacher account {username!r} created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
