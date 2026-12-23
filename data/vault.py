"""Local envelope for the offline custodian. Verification returns only a digest."""
import hashlib
from pathlib import Path
import secrets
import struct
import subprocess

MAGIC = b"ClaimCheck-v1\0"
ROOT = Path("data/eval_private/holdout-v1")


def _process(mode, password, salt, nonce, content, tag=b""):
    key = hashlib.scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1,
                         maxmem=256 * 1024**2, dklen=32)
    message = key + nonce + struct.pack("<i", len(content)) + content + tag
    result = subprocess.run(
        ["pwsh", "-NoProfile", "-NonInteractive", "-File",
         str(Path(__file__).with_suffix(".ps1")), mode],
        input=message, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError("Vault operation failed. Check credentials, integrity and PowerShell.")
    return result.stdout


def verify(blob, password):
    if not blob.startswith(MAGIC) or len(blob) <= len(MAGIC) + 44:
        raise ValueError("Invalid archive")
    body = blob[len(MAGIC):]
    digest = _process("verify", password, body[:16], body[16:28], body[28:-16], body[-16:])
    if len(digest) != 32:
        raise ValueError("Missing verification digest")
    return digest


def write_archive(path, payload, password):
    if path.exists():
        raise FileExistsError(path)
    if len(password) < 20 or not password.strip():
        raise ValueError("Use a new, long offline passphrase")
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    blob = MAGIC + salt + nonce + _process("seal", password, salt, nonce, payload)
    if verify(blob, password) != hashlib.sha256(payload).digest():
        raise ValueError("Archive round trip failed")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(blob)
    if path.read_bytes() != blob:
        raise ValueError("Archive write failed")
    return hashlib.sha256(blob).hexdigest()


def ask_password(confirm):
    import tkinter as tk
    from tkinter import simpledialog, messagebox

    window = tk.Tk()
    window.withdraw()
    window.attributes("-topmost", True)
    try:
        while True:
            password = simpledialog.askstring(
                "ClaimCheck offline seal", "Enter a private passphrase (20+ characters).\n"
                "Keep a copy offline. There is no reset. Do not share it in chat.",
                show="*", parent=window)
            if password is None:
                raise SystemExit("Cancelled")
            if not confirm:
                return password
            if len(password.strip()) >= 20:
                again = simpledialog.askstring("Confirm offline seal", "Repeat your passphrase.",
                                              show="*", parent=window)
                if again is None:
                    raise SystemExit("Cancelled")
                if password == again:
                    return password
            messagebox.showerror("Try again", "Passphrase too short or entries differ.", parent=window)
    finally:
        window.destroy()
