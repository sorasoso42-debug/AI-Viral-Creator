
from datetime import datetime
from pathlib import Path

PERSONA = "RAKA AI"
NICHE = "Produk praktis dan solusi sehari-hari"

CONTENTS = [
    {
        "topic": "Masalah sehari-hari",
        "hook": "Pernah mengalami masalah seperti ini? Coba lihat cara sederhana berikut!",
        "script": "Banyak orang mengalami masalah ini. Ada produk praktis yang bisa membantu pekerjaan menjadi lebih mudah. Lihat cara penggunaannya dan pertimbangkan apakah cocok untuk kebutuhanmu.",
        "cta": "Cek detail produk melalui tautan yang tersedia."
    },
    {
        "topic": "Produk unik",
        "hook": "Awalnya saya kira barang ini biasa saja, ternyata ada kegunaannya!",
        "script": "Produk ini punya fungsi yang menarik. Mari lihat detail, cara penggunaan, dan manfaat praktisnya dalam kehidupan sehari-hari.",
        "cta": "Lihat detail produknya sebelum memutuskan membeli."
    },
    {
        "topic": "Tips hemat waktu",
        "hook": "Cara sederhana ini mungkin bisa menghemat waktumu!",
        "script": "Tidak semua pekerjaan harus dilakukan dengan cara yang rumit. Peralatan yang tepat dapat membantu pekerjaan sehari-hari menjadi lebih praktis.",
        "cta": "Simpan video ini dan cek produk yang dibahas."
    }
]

def main():
    today = datetime.now().strftime("%d-%m-%Y")
    output = Path("output")
    output.mkdir(exist_ok=True)

    selected = CONTENTS[datetime.now().timetuple().tm_yday % len(CONTENTS)]

    report = [
        f"# AI VIRAL CREATOR",
        f"## Tanggal: {today}",
        f"Karakter: {PERSONA}",
        f"Niche: {NICHE}",
        "",
        "## Rencana produksi hari ini",
    ]

    for i, item in enumerate(CONTENTS, 1):
        report.extend([
            f"### Video {i}: {item['topic']}",
            f"**Hook:** {item['hook']}",
            f"**Naskah:** {item['script']}",
            f"**CTA:** {item['cta']}",
            "**Durasi target:** 15–30 detik",
            "**Format:** Vertikal 9:16",
            ""
        ])

    report.extend([
        "## Fokus eksperimen hari ini",
        f"Topik pilihan sistem: {selected['topic']}",
        "Ukur retensi, tayangan, interaksi dan klik.",
        "",
        "Catatan: Ini adalah mesin template awal, "
        "belum menggunakan model AI eksternal atau data tren langsung."
    ])

    filename = output / "content_plan.md"
    filename.write_text("\n".join(report), encoding="utf-8")

    print("AI VIRAL CREATOR BERHASIL DIJALANKAN")
    print(f"Hasil tersimpan: {filename}")

if __name__ == "__main__":
    main()
