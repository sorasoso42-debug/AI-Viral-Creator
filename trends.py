import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone

URL = "https://trends.google.com/trending/rss?geo=ID"
NS = {"ht": "https://trends.google.com/trending/rss"}

CATEGORIES = {
    "Rumah Tangga": [
        "rumah", "dapur", "cleaning", "kebersihan",
        "storage", "peralatan", "dekorasi"
    ],
    "Gadget": [
        "hp", "smartphone", "android", "gadget",
        "charger", "earphone", "teknologi"
    ],
    "Fashion": [
        "fashion", "baju", "sepatu", "celana",
        "tas", "outfit", "pakaian"
    ],
    "Kecantikan": [
        "skincare", "makeup", "kosmetik",
        "serum", "beauty", "perawatan"
    ],
    "Makanan": [
        "makanan", "minuman", "resep",
        "kopi", "kuliner", "masakan"
    ]
}

def classify(keyword):
    text = keyword.lower()

    for category, words in CATEGORIES.items():
        if any(word in text for word in words):
            return category

    return "Belum terkategori"

def main():
    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())

    items = root.findall("./channel/item")

    if not items:
        raise ValueError("Google Trends tidak mengembalikan data.")

    trends = []

    for item in items:
        keyword = item.findtext("title", default="").strip()

        if not keyword:
            continue

        trends.append({
            "keyword": keyword,
            "traffic": item.findtext(
                "ht:approx_traffic",
                default="Tidak tersedia",
                namespaces=NS
            ),
            "published": item.findtext(
                "pubDate", default="Tidak tersedia"
            ),
            "category": classify(keyword)
        })

    output = Path("output")
    output.mkdir(exist_ok=True)

    report = [
        "# AI TREND SCANNER",
        "",
        f"Indonesia | {datetime.now(timezone.utc).isoformat()}",
        "",
        "Sumber: Google Trends RSS",
        "Catatan: Traffic merupakan estimasi, bukan volume absolut.",
        ""
    ]

    for i, trend in enumerate(trends, 1):
        report.extend([
            f"## {i}. {trend['keyword']}",
            f"- Traffic: {trend['traffic']}",
            f"- Kategori: {trend['category']}",
            f"- Waktu: {trend['published']}",
            ""
        ])

    relevant = [
        t for t in trends
        if t["category"] != "Belum terkategori"
    ]

    report.extend([
        "## Rekomendasi awal",
        f"Jumlah tren ditemukan: {len(trends)}",
        f"Tren cocok kategori produk: {len(relevant)}",
        "",
        "Tren ini adalah sinyal pencarian, bukan bukti penjualan.",
        "Periksa relevansi sebelum membuat konten affiliate."
    ])

    (output / "trend_report.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    print("TREND SCANNER BERHASIL")
    print("Jumlah tren:", len(trends))
    print("Relevan dengan kategori:", len(relevant))
    print("Laporan: output/trend_report.md")

if __name__ == "__main__":
    main()
