
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIBRARY = ROOT / "production_library"
INDEX = LIBRARY / "index.json"
DASHBOARD = LIBRARY / "index.html"


def main():
    if not INDEX.exists():
        raise FileNotFoundError("Production Library index.json tidak ditemukan.")

    with open(INDEX, "r", encoding="utf-8") as file:
        data = json.load(file)

    productions = data.get("productions", [])

    # Mencegah penulisan data JSON merusak elemen script HTML.
    safe_data = json.dumps(
        productions, ensure_ascii=False
    ).replace("</", "<\\/")

    html = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAKA AI Production Dashboard</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    padding: 20px;
    background: #101827;
    color: #f1f5f9;
    font-family: Arial, sans-serif;
}
main { max-width: 1000px; margin: auto; }
h1 { margin-bottom: 5px; }
.muted { color: #94a3b8; }
.stats {
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(140px,1fr));
    gap: 12px;
    margin: 22px 0;
}
.stat, .card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 16px;
}
.stat strong {
    display: block;
    font-size: 28px;
    margin-top: 8px;
}
input, select {
    width: 100%;
    padding: 13px;
    margin: 6px 0 14px;
    border: 1px solid #475569;
    border-radius: 8px;
    background: #1e293b;
    color: white;
    font-size: 15px;
}
.card { margin-bottom: 12px; }
.card h3 { overflow-wrap: anywhere; }
.status { color: #34d399; font-weight: bold; }
.status.fail { color: #f87171; }
.links {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 14px;
}
a { color: #7dd3fc; }
.empty { padding: 25px; text-align: center; }
</style>
</head>
<body>
<main>
<h1>RAKA AI Production Library</h1>
<p class="muted">Production History & Quality Control Dashboard</p>

<section class="stats">
<div class="stat">Total Produksi<strong id="total">0</strong></div>
<div class="stat">Total Produk<strong id="products">0</strong></div>
<div class="stat">Total Prompt<strong id="prompts">0</strong></div>
<div class="stat">QC PASS<strong id="passed">0</strong></div>
</section>

<h2>Riwayat Produksi</h2>
<input id="search" placeholder="Cari nama produk atau nomor produksi...">
<select id="filter">
<option value="">Semua Status QC</option>
<option value="PASS">PASS</option>
<option value="FAIL">FAIL</option>
</select>

<div id="results"></div>
<p class="muted">RAKA AI Production Library</p>
</main>

<script id="production-data" type="application/json">__DATA__</script>
<script>
const data = JSON.parse(
    document.getElementById("production-data").textContent
);

const uniqueProducts = new Set(data.map(x => x.product));
const passed = data.filter(
    x => x.quality_control_status === "PASS"
).length;

document.getElementById("total").textContent = data.length;
document.getElementById("products").textContent = uniqueProducts.size;
document.getElementById("prompts").textContent =
    data.reduce((sum, x) => sum + (Number(x.total_prompts) || 0), 0);
document.getElementById("passed").textContent = passed;

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));
}

function render() {
    const query = document.getElementById("search")
        .value.toLowerCase();
    const status = document.getElementById("filter").value;

    const filtered = data.filter(x =>
        (String(x.product).toLowerCase().includes(query) ||
         String(x.production_id).toLowerCase().includes(query)) &&
        (!status || x.quality_control_status === status)
    );

    const results = document.getElementById("results");

    if (!filtered.length) {
        results.innerHTML = '<div class="empty">Tidak ada arsip ditemukan.</div>';
        return;
    }

    results.innerHTML = filtered.slice().reverse().map(x => {
        const product = escapeHTML(x.product);
        const id = escapeHTML(x.production_id);
        const date = escapeHTML(x.created_at);
        const qc = escapeHTML(x.quality_control_status);
        const count = Number(x.total_prompts) || 0;

        const slug = String(x.product)
            .replace(/[^a-zA-Z0-9]+/g, "-")
            .replace(/^-|-$/g, "") || "Unknown-Product";

        const base = encodeURIComponent(slug) + "/" +
                     encodeURIComponent(String(x.production_id));

        let links = '<a href="' + base +
            '/qc_report.json">Laporan QC</a>';

        for (let i = 1; i <= count; i++) {
            links += '<a href="' + base +
                '/prompts/video_prompt_' + i + '.json">Prompt ' + i + '</a>';
        }

        return `
        <article class="card">
            <h3>${id}</h3>
            <p>Produk: ${product}</p>
            <p>Tanggal: ${date}</p>
            <p>Jumlah prompt: ${count}</p>
            <p class="status ${qc === 'PASS' ? '' : 'fail'}">
                QC: ${qc}
            </p>
            <div class="links">${links}</div>
        </article>`;
    }).join("");
}

document.getElementById("search").addEventListener("input", render);
document.getElementById("filter").addEventListener("change", render);
render();
</script>
</body>
</html>
"""

    html = html.replace("__DATA__", safe_data)

    DASHBOARD.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD.write_text(html, encoding="utf-8")

    print("RAKA AI PRODUCTION DASHBOARD")
    print(f"Total productions: {len(productions)}")
    print(f"Dashboard: {DASHBOARD}")
    print("Status: SUCCESS")


if __name__ == "__main__":
    main()
