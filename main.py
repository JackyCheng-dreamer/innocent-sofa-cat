import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "entry.jpg")
DEFAULT_DST = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED_SHA256 = "ae352b5fc16caedc0364da2922e8e78707670df21e0f70f9bd440435f1eeb662"


def is_valid_image_bytes(data: bytes) -> bool:
    if not data or len(data) > MAX_BYTES:
        return False
    is_jpeg = len(data) >= 4 and data[:3] == b"\xff\xd8\xff" and data[-2:] == b"\xff\xd9"
    is_png = len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n"
    return is_jpeg or is_png


def write_entry(dst: str) -> None:
    with open(SRC, "rb") as f:
        data = f.read()

    if not is_valid_image_bytes(data):
        raise ValueError(f"Invalid image payload ({len(data)} bytes)")

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")

    out_dir = os.path.dirname(os.path.abspath(dst))
    os.makedirs(out_dir, exist_ok=True)
    tmp = f"{dst}.tmp"
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, dst)


def main() -> None:
    dst = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DST
    write_entry(dst)


if __name__ == "__main__":
    main()
