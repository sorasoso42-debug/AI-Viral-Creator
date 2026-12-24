
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent

LIBRARY = ROOT / "production_library"
INDEX_FILE = LIBRARY / "index.json"
VIDEO_DIR = ROOT / "output" / "videos"


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():
    print("RAKA AI VIDEO TRACKER")
    print("=====================")

    if not INDEX_FILE.exists():
        raise FileNotFoundError("Production index tidak ditemukan.")

    index = read_json(INDEX_FILE)
    production_id = index.get("last_production")

    if not production_id:
        raise ValueError("Production ID tidak ditemukan.")

    entries = [
        item for item in index["productions"]
        if item["production_id"] == production_id
    ]

    if not entries:
        raise ValueError("Produksi tidak ditemukan dalam index.")

    production = entries[-1]
    product = production["product"]

    import re
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", str(product))
    slug = slug.strip("-") or "Unknown-Product"

    archive = LIBRARY / slug / production_id

    if not archive.exists():
        raise FileNotFoundError("Folder arsip produksi tidak ditemukan.")

    manifest_file = archive / "google_flow" / "flow_manifest.json"

    if not manifest_file.exists():
        raise FileNotFoundError("Flow manifest tidak ditemukan.")

    manifest = read_json(manifest_file)

    VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    for number in range(1, 5):
        filename = f"video_{number}.mp4"
        video_path = VIDEO_DIR / filename

        if video_path.exists():
            if video_path.stat().st_size == 0:
                raise ValueError(f"{filename} kosong.")

            result = {
                "video_number": number,
                "filename": filename,
                "status": "COMPLETED",
                "size_bytes": video_path.stat().st_size,
                "sha256": sha256_file(video_path)
            }

            print(f"Video {number}: COMPLETED")

        else:
            result = {
                "video_number": number,
                "filename": filename,
                "status": "PENDING"
            }

            print(f"Video {number}: PENDING")

        results.append(result)

    completed = sum(
        1 for item in results
        if item["status"] == "COMPLETED"
    )

    status = {
        "engine": "RAKA AI Video Tracker",
        "production_id": production_id,
        "product": product,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "total_videos": 4,
        "completed": completed,
        "pending": 4 - completed,
        "overall_status": (
            "COMPLETED" if completed == 4
            else "IN_PROGRESS" if completed > 0
            else "WAITING_FOR_VIDEO"
        ),
        "videos": results
    }

    write_json(archive / "video_status.json", status)

    print("=====================")
    print(f"Production: {production_id}")
    print(f"Completed: {completed}/4")
    print(f"Pending: {4 - completed}")
    print(f"Status: {status['overall_status']}")
    print("TRACKER SUCCESS")


if __name__ == "__main__":
    main()
