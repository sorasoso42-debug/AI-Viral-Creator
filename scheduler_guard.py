
import json
import os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

INDEX_FILE = Path("production_library/index.json")
WITA = ZoneInfo("Asia/Makassar")


def already_scheduled_today():
    today = datetime.now(WITA).date()

    if not INDEX_FILE.exists():
        return False

    with open(INDEX_FILE, "r", encoding="utf-8") as file:
        index = json.load(file)

    for production in index.get("productions", []):
        if production.get("trigger_type") != "scheduled":
            continue

        created_at = production.get("created_at")

        if not created_at:
            continue

        timestamp = datetime.fromisoformat(
            created_at.replace("Z", "+00:00")
        )

        if timestamp.astimezone(WITA).date() == today:
            return True

    return False


def main():
    event = os.environ.get("GITHUB_EVENT_NAME", "manual")
    skip = event == "schedule" and already_scheduled_today()

    output = os.environ.get("GITHUB_OUTPUT")

    if output:
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"skip={'true' if skip else 'false'}\n")

    if skip:
        print("SCHEDULE SKIPPED: Produksi otomatis hari ini sudah ada.")
    else:
        print("SCHEDULE CHECK PASSED: Produksi boleh dijalankan.")


if __name__ == "__main__":
    main()
