
import csv
from pathlib import Path

WEIGHTS = {
    "demand": 0.30,
    "competition": 0.20,
    "commission": 0.20,
    "viral": 0.20,
    "ease": 0.10
}

def score_product(product):
    competition_score = 100 - product["competition"]

    score = (
        product["demand"] * WEIGHTS["demand"]
        + competition_score * WEIGHTS["competition"]
        + product["commission"] * WEIGHTS["commission"]
        + product["viral"] * WEIGHTS["viral"]
        + product["ease"] * WEIGHTS["ease"]
    )
    return round(score, 1)

def main():
    path = Path("products.csv")

    if not path.exists():
        print("File products.csv belum tersedia.")
        return

    products = []

    with path.open(encoding="utf-8-sig") as f:
        for p in csv.DictReader(f):
            for key in WEIGHTS:
                p[key] = float(p[key])

            p["score"] = score_product(p)
            products.append(p)

    products.sort(key=lambda x: x["score"], reverse=True)

    output = ["# MARKET INTELLIGENCE REPORT", ""]

    for i, p in enumerate(products, 1):
        output.extend([
            f"## {i}. {p['product']}",
            f"Skor potensi: {p['score']}/100",
            f"Permintaan: {p['demand']}/100",
            f"Persaingan: {p['competition']}/100",
            f"Komisi: {p['commission']}/100",
            f"Potensi visual: {p['viral']}/100",
            f"Kemudahan konten: {p['ease']}/100",
            ""
        ])

    Path("output").mkdir(exist_ok=True)
    Path("output/market_report.md").write_text(
        "\n".join(output), encoding="utf-8"
    )

    print("Market Intelligence selesai.")
    print(f"{len(products)} produk berhasil dianalisis.")

if __name__ == "__main__":
    main()
