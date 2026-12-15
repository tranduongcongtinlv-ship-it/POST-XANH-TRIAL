# Ghi gio bat dau dung thu. Neu may da co gio thi giu nguyen, khong doi som hon.
import argparse
import json
import re
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HASH_RE = re.compile(r"^[0-9a-f]{64}$")


def write_trial(root: Path, device_hash: str, now: datetime) -> tuple[str, str]:
    cleaned = device_hash.strip().lower()
    if not HASH_RE.fullmatch(cleaned):
        raise SystemExit("Mã máy không hợp lệ.")
    path = root / "trials" / f"{cleaned}.json"
    if path.exists():
        return "exists", path.read_text(encoding="utf-8").strip()
    path.parent.mkdir(parents=True, exist_ok=True)
    moment = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = json.dumps({"start": moment}, separators=(",", ":"))
    path.write_text(payload + "\n", encoding="utf-8")
    return "created", payload


def self_test() -> None:
    root = Path(tempfile.mkdtemp())
    device_hash = "ab" * 32
    first_now = datetime(2026, 12, 15, 1, 0, tzinfo=timezone.utc)
    status, payload = write_trial(root, device_hash, first_now)
    if status != "created" or payload != '{"start":"2026-12-15T01:00:00Z"}':
        raise SystemExit("Ghi lần đầu chưa đúng.")
    later = first_now + timedelta(hours=5)
    status, again = write_trial(root, device_hash.upper(), later)
    if status != "exists" or again != payload:
        raise SystemExit("Lần sau đã đổi giờ bắt đầu.")
    try:
        write_trial(root, "../etc/passwd", first_now)
    except SystemExit:
        print("Tự kiểm tra dùng thử: đạt.")
        return
    raise SystemExit("Mã máy xấu vẫn được ghi.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hash", default="")
    parser.add_argument("--root", default=".")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.hash:
        raise SystemExit("Thiếu mã máy.")
    status, payload = write_trial(Path(args.root), args.hash, datetime.now(timezone.utc))
    print(status)
    print(payload)


if __name__ == "__main__":
    main()
