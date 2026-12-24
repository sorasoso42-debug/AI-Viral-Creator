
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIBRARY = ROOT / "production_library"
INDEX = LIBRARY / "index.json"
DASHBOARD = LIBRARY / "index.html"


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def safe_slug(name):
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", str(name))
    return slug.strip("-") or "Unknown-Product"


def main():
    print("RAKA AI PRODUCTION MONITOR")

    if not INDEX.exists():
        raise FileNotFoundError("Production index tidak ditemukan.")

    index = read_json(INDEX)
    productions = []

    for item in index.get("productions", []):
        product = item["product"]
        production_id = item["production_id"]

        archive = LIBRARY / safe_slug(product) / production_id
        tracker_file = archive / "video_status.json"

        video_status = {
            "completed": 0,
            "pending": 4,
            "overall_status": "WAITING_FOR_VIDEO"
        }

        if tracker_file.exists():
            video_status = read_json(tracker_file)

        record = dict(item)
        record["video_status"] = video_status
        productions.append(record)

    total = len(productions)

    data = json.dumps(
        productions, ensure_ascii=False
    ).replace("</", "<\\/")

    html = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAKA AI Production Monitor</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    padding: 20px;
    background: #101827;
    color: #f1f5f9;
    font-family: Arial, sans-serif;
}

main {
    max-width: 1100px;
    margin: auto;
}

h1 { margin-bottom: 5px; }

h2 { margin-top: 30px; }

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
    font-size: 27px;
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
.pending { color: #fbbf24; }
.fail { color: #f87171; }

.progress {
    height: 9px;
    background: #334155;
    border-radius: 10px;
    overflow: hidden;
    margin: 10px 0;
}

.bar {
    height: 100%;
    background: #10b981;
}

.links {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 14px;
}

a { color: #7dd3fc; }

.empty {
    padding: 25px;
    text-align: center;
    color: #94a3b8;
}

.daily-row {
    background: #1e293b;
    border: 1px solid #334155;
    padding: 13px;
    margin-bottom: 9px;
    border-radius: 9px;
}

.daily-bar {
    height: 8px;
    background: #334155;
    border-radius: 10px;
    margin-top: 9px;
    overflow: hidden;
}

.daily-fill {
    height: 100%;
    background: #38bdf8;
}

</style>
</head>

<body>
<main>

<h1>RAKA AI Production Dashboard</h1>
<p class="muted">Daily Production Monitoring System</p>

<section class="stats">

<div class="stat">
Total Produksi
<strong id="total">0</strong>
</div>

<div class="stat">
Produksi Hari Ini
<strong id="today">0</strong>
</div>

<div class="stat">
Total Produk
<strong id="products">0</strong>
</div>

<div class="stat">
Total Prompt
<strong id="prompts">0</strong>
</div>

<div class="stat">
QC PASS
<strong id="qcpass">0</strong>
</div>

<div class="stat">
QC FAIL
<strong id="qcfail">0</strong>
</div>

<div class="stat">
Video Selesai
<strong id="completed">0</strong>
</div>

<div class="stat">
Video Pending
<strong id="pending">0</strong>
</div>

<div class="stat">
Penyelesaian Video
<strong id="percentage">0%</strong>
</div>

</section>

<h2>Produksi Terakhir</h2>
<div class="card" id="latest">
Belum ada data produksi.
</div>

<h2>Riwayat Produksi Harian</h2>
<div id="daily-history"></div>

<h2>Daftar Arsip Produksi</h2>

<input id="search"
placeholder="Cari nama produk atau nomor produksi...">

<select id="filter">
<option value="">Semua Status</option>
<option value="PASS">QC PASS</option>
<option value="FAIL">QC FAIL</option>
<option value="COMPLETED">Video Completed</option>
<option value="IN_PROGRESS">Video In Progress</option>
<option value="WAITING_FOR_VIDEO">Waiting for Video</option>
</select>

<div id="results"></div>

<p class="muted">RAKA AI Production Library</p>

<script id="production-data" type="application/json">__DATA__</script>

<script>
const data = JSON.parse(
    document.getElementById("production-data").textContent
);

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));
}

function dateKey(value) {
    if (!value) return "Tanggal tidak tersedia";
    return String(value).substring(0, 10);
}

const products = new Set(data.map(x => x.product));

const completed = data.reduce(
    (sum, x) => sum + Number(x.video_status.completed || 0), 0
);

const pending = data.reduce(
    (sum, x) => sum + Number(x.video_status.pending || 0), 0
);

const qcPass = data.filter(
    x => x.quality_control_status === "PASS"
).length;

const qcFail = data.filter(
    x => x.quality_control_status === "FAIL"
).length;

const totalVideos = completed + pending;

const percentage = totalVideos
    ? Math.round(completed / totalVideos * 100)
    : 0;

const today = new Date().toLocaleDateString("en-CA");

const todayCount = data.filter(
    x => dateKey(x.created_at) === today
).length;

document.getElementById("total").textContent = data.length;
document.getElementById("today").textContent = todayCount;
document.getElementById("products").textContent = products.size;

document.getElementById("prompts").textContent =
    data.reduce((sum, x) => sum + Number(x.total_prompts || 0), 0);

document.getElementById("qcpass").textContent = qcPass;
document.getElementById("qcfail").textContent = qcFail;
document.getElementById("completed").textContent = completed;
document.getElementById("pending").textContent = pending;
document.getElementById("percentage").textContent = percentage + "%";

// Produksi terakhir

const sorted = data.slice().sort((a, b) =>
    String(b.created_at || "").localeCompare(
        String(a.created_at || "")
    )
);

if (sorted.length) {
    const last = sorted[0];

    document.getElementById("latest").innerHTML =
        "<strong>" + escapeHTML(last.production_id) + "</strong>" +
        "<p>Produk: " + escapeHTML(last.product) + "</p>" +
        "<p>Tanggal: " + escapeHTML(last.created_at) + "</p>" +
        "<p>Status QC: " +
        escapeHTML(last.quality_control_status) + "</p>";
}

// Riwayat produksi berdasarkan tanggal

const daily = {};

data.forEach(x => {
    const date = dateKey(x.created_at);
    daily[date] = (daily[date] || 0) + 1;
});

const dailyEntries = Object.entries(daily)
    .sort((a, b) => b[0].localeCompare(a[0]))
    .slice(0, 14);

const maxDaily = Math.max(
    1,
    ...dailyEntries.map(x => x[1])
);

document.getElementById("daily-history").innerHTML =
    dailyEntries.length
    ? dailyEntries.map(([date, count]) => `
        <div class="daily-row">
            <strong>${escapeHTML(date)}</strong>
            <span> — ${count} produksi</span>
            <div class="daily-bar">
                <div class="daily-fill"
                     style="width:${count / maxDaily * 100}%">
                </div>
            </div>
        </div>
    `).join("")
    : '<div class="empty">Belum ada riwayat produksi.</div>';

// Daftar arsip

function render() {
    const query = document.getElementById("search")
        .value.toLowerCase();

    const filter = document.getElementById("filter").value;

    const filtered = data.filter(x => {
        const matchesSearch =
            String(x.product).toLowerCase().includes(query) ||
            String(x.production_id).toLowerCase().includes(query);

        const videoStatus = x.video_status.overall_status;

        const matchesFilter =
            !filter ||
            x.quality_control_status === filter ||
            videoStatus === filter;

        return matchesSearch && matchesFilter;
    });

    const results = document.getElementById("results");

    if (!filtered.length) {
        results.innerHTML =
            '<div class="empty">Tidak ada arsip ditemukan.</div>';
        return;
    }

    results.innerHTML = filtered.slice().reverse().map(x => {
        const product = escapeHTML(x.product);
        const id = escapeHTML(x.production_id);
        const date = escapeHTML(x.created_at);
        const qc = escapeHTML(x.quality_control_status);

        const completed = Number(x.video_status.completed || 0);
        const pending = Number(x.video_status.pending || 0);
        const percent = Math.max(0, Math.min(
            100, Math.round(completed / 4 * 100)
        ));

        const videoStatus = escapeHTML(
            x.video_status.overall_status
        );

        const slug = String(x.product)
            .replace(/[^a-zA-Z0-9]+/g, "-")
            .replace(/^-|-$/g, "") || "Unknown-Product";

        const base = encodeURIComponent(slug) + "/" +
                     encodeURIComponent(String(x.production_id));

        let links = '<a href="' + base +
            '/qc_report.json">Laporan QC</a>';

        for (let i = 1; i <= 4; i++) {
            links += '<a href="' + base +
                '/prompts/video_prompt_' + i + '.json">Prompt ' +
                i + '</a>';
        }

        return `
        <article class="card">
            <h3>${id}</h3>
            <p>Produk: ${product}</p>
            <p>Tanggal: ${date}</p>
            <p>QC: <span class="status">${qc}</span></p>
            <p>Video selesai: ${completed}/4</p>
            <p>Video pending: ${pending}</p>
            <div class="progress">
                <div class="bar" style="width:${percent}%"></div>
            </div>
            <p>Status video: <strong>${videoStatus}</strong></p>
            <div class="links">${links}</div>
        </article>`;
    }).join("");
}

document.getElementById("search").addEventListener("input", render);
document.getElementById("filter").addEventListener("change", render);

render();
</script>

</main>
</body>
</html>
"""

    html = html.replace("__DATA__", data)

    DASHBOARD.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD.write_text(html, encoding="utf-8")

    print("==============================")
    print(f"Total productions: {total}")
    print("Production monitor generated successfully")
    print(f"Location: {DASHBOARD}")


if __name__ == "__main__":
    main()
