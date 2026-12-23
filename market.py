
import csv
from pathlib import Path

WEIGHTS = {
    "demand": 0.30,
    "competition": 0.20,
    "commission": 0.20,
    "viral": 0.20,
    "ease": 0.10
}

ALIASES = {
    "product": ["product", "produk", "name", "nama"],
    "demand": ["demand", "permintaan"],
    "competition": ["competition", "persaingan"],
    "commission": ["commission", "komisi"],
    "viral": ["viral", "virality"],
    "ease": ["ease", "kemudahan"]
}

def score_product(p):
    return round(
        p["demand"] * 0.30
        + (100 - p["competition"]) * 0.20
        + p["commission"] * 0.20
        + p["viral"] * 0.20
        + p["ease"] * 0.10,
        1
    )

def main():
    path = Path("products.csv")

    if not path.exists():
        raise FileNotFoundError(
            "products.csv tidak ditemukan di folder utama repository."
        )

    raw = path.read_text(encoding="utf-8-sig").strip()

    if not raw:
        raise ValueError("products.csv kosong.")

    try:
        dialect = csv.Sniffer().sniff(raw[:2048], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel

    reader = csv.DictReader(raw.splitlines(), dialect=dialect)

    if not reader.fieldnames:
        raise ValueError("Header CSV tidak ditemukan.")

    # Normalisasi nama kolom
    headers = {
        str(h).strip().lower(): h
        for h in reader.fieldnames if h
    }

    mapped = {}

    for required, aliases in ALIASES.items():
        found = next(
            (headers[a] for a in aliases if a in headers),
            None
        )
        if found is None:
            raise ValueError(
                f"Kolom '{required}' tidak ditemukan. "
                f"Kolom terbaca: {list(headers.keys())}"
            )
        mapped[required] = found

    products = []

    for row_number, row in enumerate(reader, start=2):
        product = {}

        for field, original in mapped.items():
            value = str(row.get(original, "") or "").strip()

            if not value:
                raise ValueError(
                    f"Data kosong pada kolom {field}, baris {row_number}"
                )

            if field == "product":
                product[field] = value
            else:
                try:
                    product[field] = float(value.replace(",", "."))
                except ValueError:
                    raise ValueError(
                        f"Nilai angka tidak valid: {field}, "
                        f"baris {row_number}: {value}"
                    )

                if not 0 <= product[field] <= 100:
                    raise ValueError(
                        f"Nilai {field} harus antara 0 dan 100."
                    )

        product["score"] = score_product(product)
        products.append(product)

    if not products:
        raise ValueError("Belum ada data produk untuk dianalisis.")

    products.sort(key=lambda x: x["score"], reverse=True)

    output = Path("output")
    output.mkdir(exist_ok=True)

    report = [
        "# AI MARKET INTELLIGENCE",
        "",
        "Catatan: skor berdasarkan data masukan, bukan tren pasar langsung.",
        "",
    ]

    for i, p in enumerate(products, 1):
        report.extend([
            f"## {i}. {p['product']}",
            f"Skor: {p['score']}/100",
            f"Permintaan: {p['demand']}",
            f"Persaingan: {p['competition']}",
            f"Komisi: {p['commission']}",
            f"Potensi visual: {p['viral']}",
            f"Kemudahan konten: {p['ease']}",
            ""
        ])

    (output / "market_report.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    print("MARKET INTELLIGENCE BERHASIL")
    print(f"Jumlah produk: {len(products)}")
    print(f"Produk terbaik: {products[0]['product']}")
    print(f"Skor: {products[0]['score']}")
    print("Laporan: output/market_report.md")

if __name__ == "__main__":
    main()
