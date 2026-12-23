
import json
from pathlib import Path

def main():
    config = Path("character.json")

    if not config.exists():
        raise FileNotFoundError("character.json tidak ditemukan")

    character = json.loads(config.read_text(encoding="utf-8"))

    required = [
        "character_name",
        "brand_name",
        "visual_age",
        "outfit",
        "personality",
        "language"
    ]

    for field in required:
        if field not in character:
            raise ValueError(f"Konfigurasi kurang: {field}")

    output = Path("output")
    output.mkdir(exist_ok=True)

    prompt = f"""
# CHARACTER MASTER PROFILE

Nama: {character['character_name']}
Brand: {character['brand_name']}
Usia visual: {character['visual_age']}
Penampilan: {character['outfit']}
Bahasa: {character['language']}
Kepribadian: {', '.join(character['personality'])}

## VISUAL RULES

- Pertahankan identitas karakter.
- Jangan mengganti bentuk wajah.
- Pertahankan gaya rambut.
- Pertahankan karakter suara.
- Gunakan pencahayaan natural.
- Hindari perubahan identitas antarvideo.

## BRAND RULES

- Jujur dalam menjelaskan produk.
- Jangan membuat klaim palsu.
- Jangan menjanjikan hasil yang tidak terbukti.
- Ungkapkan identitas sebagai karakter virtual.
"""

    (output / "character_master.txt").write_text(
        prompt.strip(), encoding="utf-8"
    )

    print("RAKA CHARACTER ENGINE BERHASIL")
    print("Karakter:", character["character_name"])
    print("Brand:", character["brand_name"])
    print("Master profile berhasil dibuat.")

if __name__ == "__main__":
    main()
