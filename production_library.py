
import json
import re
import shutil
import os
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# RAKA AI PRODUCTION LIBRARY

ROOT = Path(__file__).resolve().parent

PROMPT_DIR = ROOT / "output" / "prompts"
QC_FILE = ROOT / "output" / "quality_report.json"

LIBRARY_DIR = ROOT / "production_library"
INDEX_FILE = LIBRARY_DIR / "index.json"

WITA = ZoneInfo("Asia/Makassar")


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def safe_slug(name):
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", str(name))
    return slug.strip("-") or "Unknown-Product"


def get_product_name(prompt):
    product = prompt.get("product", "Unknown-Product")

    if isinstance(product, dict):
        product = product.get("name", "Unknown-Product")

    return str(product)


def get_trigger_type():
    event = os.environ.get("GITHUB_EVENT_NAME", "manual")

    if event == "schedule":
        return "scheduled"

    if event == "workflow_dispatch":
        return "manual"

    return "push"


def get_next_production_id():
    today = datetime.now(WITA).strftime("%Y%m%d")
    pattern = re.compile(rf"^RAKA-{today}-(\d+)$")

    highest = 0

    if LIBRARY_DIR.exists():
        for folder in LIBRARY_DIR.glob("*/RAKA-*"):
            if folder.is_dir():
                match = pattern.match(folder.name)

                if match:
                    highest = max(highest, int(match.group(1)))

    return f"RAKA-{today}-{highest + 1:03d}"


def load_index():
    if INDEX_FILE.exists():
        return read_json(INDEX_FILE)

    return {
        "engine": "RAKA AI Production Library",
        "total_productions": 0,
        "productions": []
    }


def main():
    print("RAKA AI PRODUCTION LIBRARY")
    print("=========================")

    if not PROMPT_DIR.exists():
        raise FileNotFoundError("Prompt directory tidak ditemukan.")

    if not QC_FILE.exists():
        raise FileNotFoundError("Quality Control report tidak ditemukan.")

    prompt_files = sorted(
        PROMPT_DIR.glob("video_prompt_*.json"),
        key=lambda path: int(
            re.search(r"video_prompt_(\d+)", path.stem).group(1)
        )
    )

    if len(prompt_files) != 4:
        raise ValueError(
            f"Harus ada 4 prompt. Ditemukan: {len(prompt_files)}"
        )

    prompts = [read_json(path) for path in prompt_files]
    qc_report = read_json(QC_FILE)

    product_name = get_product_name(prompts[0])

    if any(get_product_name(p) != product_name for p in prompts):
        raise ValueError("Nama produk pada prompt tidak konsisten.")

    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)

    production_id = get_next_production_id()
    product_folder = LIBRARY_DIR / safe_slug(product_name)
    archive_folder = product_folder / production_id

    # Jangan pernah menimpa arsip sebelumnya.
    archive_folder.mkdir(parents=True, exist_ok=False)

    prompt_archive = archive_folder / "prompts"
    prompt_archive.mkdir()

    for source in prompt_files:
        shutil.copy2(source, prompt_archive / source.name)

    shutil.copy2(
        QC_FILE,
        archive_folder / "qc_report.json"
    )

    status = qc_report.get("overall_status", "UNKNOWN")
    trigger_type = get_trigger_type()

    production_info = {
        "engine": "RAKA AI Production Library",
        "production_id": production_id,
        "product": product_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "trigger_type": trigger_type,
        "total_prompts": len(prompts),
        "quality_control_status": status,
        "archive_status": "SAVED"
    }

    write_json(
        archive_folder / "production_info.json",
        production_info
    )

    index = load_index()

    index["productions"].append(production_info)
    index["total_productions"] = len(index["productions"])
    index["last_production"] = production_id

    write_json(INDEX_FILE, index)

    print("=========================")
    print("PRODUCTION ARCHIVED")
    print(f"Production ID : {production_id}")
    print(f"Product       : {product_name}")
    print(f"Prompts       : {len(prompts)}")
    print(f"QC Status     : {status}")
    print(f"Trigger       : {trigger_type}")
    print(f"Archive       : {archive_folder}")
    print("Status        : SUCCESS")


if __name__ == "__main__":
    main()
