
import json
import re
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent

PROMPT_DIR = ROOT / "output" / "prompts"
OUTPUT_DIR = ROOT / "output" / "flow_bridge"

LIBRARY_DIR = ROOT / "production_library"
INDEX_FILE = LIBRARY_DIR / "index.json"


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


def main():
    print("RAKA AI FLOW BRIDGE")
    print("===================")

    if not PROMPT_DIR.exists():
        raise FileNotFoundError("Prompt directory tidak ditemukan.")

    if not INDEX_FILE.exists():
        raise FileNotFoundError("Production Library index tidak ditemukan.")

    index = read_json(INDEX_FILE)

    production_id = index.get("last_production")

    if not production_id:
        raise ValueError("Nomor produksi terakhir tidak ditemukan.")

    prompt_files = sorted(
        PROMPT_DIR.glob("video_prompt_*.json"),
        key=lambda p: int(
            re.search(r"video_prompt_(\d+)", p.stem).group(1)
        )
    )

    if len(prompt_files) != 4:
        raise ValueError(
            f"Dibutuhkan 4 prompt. Ditemukan {len(prompt_files)}."
        )

    prompts = [read_json(p) for p in prompt_files]

    product = prompts[0].get("product", "Unknown-Product")

    if any(p.get("product") != product for p in prompts):
        raise ValueError("Produk pada empat prompt tidak konsisten.")

    for i, prompt in enumerate(prompts, start=1):
        if not prompt.get("google_flow_prompt"):
            raise ValueError(f"Google Flow prompt nomor {i} kosong.")

    archive_dir = (
        LIBRARY_DIR
        / safe_slug(product)
        / production_id
    )

    if not archive_dir.exists():
        raise FileNotFoundError(
            f"Arsip produksi tidak ditemukan: {archive_dir}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    flow_archive = archive_dir / "google_flow"
    flow_archive.mkdir(parents=True, exist_ok=True)

    manifest = {
        "engine": "RAKA AI Flow Bridge",
        "production_id": production_id,
        "product": product,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "total_prompts": 4,
        "status": "READY_FOR_GOOGLE_FLOW",
        "prompts": []
    }

    for i, prompt in enumerate(prompts, start=1):

        prompt_text = prompt["google_flow_prompt"].strip()

        filename = f"flow_prompt_{i}.txt"

        # Ekspor untuk penggunaan manual di Google Flow.
        (OUTPUT_DIR / filename).write_text(
            prompt_text + "\n",
            encoding="utf-8"
        )

        # Simpan salinan permanen pada arsip produksi.
        (flow_archive / filename).write_text(
            prompt_text + "\n",
            encoding="utf-8"
        )

        manifest["prompts"].append({
            "video_number": prompt.get("video_number", i),
            "filename": filename,
            "duration": prompt.get("duration"),
            "aspect_ratio": prompt.get("aspect_ratio"),
            "resolution": prompt.get("resolution"),
            "status": "READY"
        })

    write_json(
        OUTPUT_DIR / "flow_manifest.json",
        manifest
    )

    write_json(
        flow_archive / "flow_manifest.json",
        manifest
    )

    print("===================")
    print("FLOW BRIDGE SUCCESS")
    print(f"Production ID: {production_id}")
    print(f"Product: {product}")
    print("Exported prompts: 4")
    print(f"Output: {OUTPUT_DIR}")
    print("Status: READY_FOR_GOOGLE_FLOW")


if __name__ == "__main__":
    main()
