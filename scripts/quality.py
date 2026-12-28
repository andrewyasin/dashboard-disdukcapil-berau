"""Audit empat keluaran sebelum publikasi. Jalankan dari akar repositori."""
if __package__:
    from .normalisasi import normalisasi
else:
    from normalisasi import normalisasi

import csv
import json
import os
from collections import Counter
from datetime import date, datetime, timezone, timedelta
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder="docs"):
    root = Path(folder)
    now = datetime.now(timezone(timedelta(hours=8)))

    def rows(name):
        with (root / name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    data = json.loads((root / "data.json").read_text(encoding="utf-8"))
    reviews = rows("reviews.csv")
    by_id = {r["review_id"]: r for r in reviews}
    n = len(reviews)
    check(n and len(by_id) == n and all(k.strip() for k in by_id), "ID kosong atau ganda")
    stars, sentiments, replies, pairs = (Counter() for _ in range(4))
    dates = []
    pending = 0
    for r in reviews:
        check(r["isi"].strip(), "Isi kosong")
        day = date.fromisoformat(r["tanggal_date"])
        check(day <= now.date() and day == datetime.fromisoformat(r["tanggal"]).date(), "Tanggal tidak valid")
        dates.append(day)
        b = int(r["bintang"])
        check(1 <= b <= 5, "Bintang di luar rentang")
        label = "Negatif" if b < 3 else "Netral" if b == 3 else "Positif"
        check(label == r["sentimen"], "Sentimen tidak sesuai bintang")
        check(r["dibalas"] in ("0", "1"), "Status balasan tidak valid")
        stars[str(b)] += 1
        sentiments[label] += 1
        replies["Ya" if r["dibalas"] == "1" else "Tidak"] += 1
        pending += b < 3 and r["dibalas"] == "0"
        for topic in r["kategori"].split(", "):
            check(topic.strip(), "Topik kosong")
            pairs[r["review_id"], topic] += 1
    check(max(pairs.values()) == 1, "Pasangan ID dan topik ganda")
    for name, key in [("review_kategori.csv", "kategori"), ("kategori_lengkap.csv", "kategori_induk")]:
        table = rows(name)
        check(Counter((r["review_id"], r[key]) for r in table) == pairs, "Relasi berbeda: " + name)
        if key == "kategori_induk":
            for r in table:
                check(r["kategori"].strip() and all(r[k] == by_id[r["review_id"]][k]
                      for k in ("tanggal_date", "bintang", "sentimen", "dibalas")), "Atribut rincian berbeda")
    shown = data["reviews"]
    check(len(shown) == n, "Arsip web tidak lengkap")
    for row, item in zip(reviews, shown):
        source = row["isi_sumber"]
        normalized = normalisasi(source)
        check(source.strip() and normalized and normalized == row["isi"], "Normalisasi tidak sesuai")
        check(normalized == normalized.lower() and "." not in normalized and "," not in normalized,
              "Kapitalisasi atau tanda baca tidak sesuai")
        check(int(row["jumlah_kata"]) == len(normalized.split()), "Jumlah kata tidak sesuai")
        if source.startswith(("'=", "'+", "'-", "'@")):
            source = source[1:]
        check(source == item["isi_sumber"], "Teks sumber berbeda")
        clean = row["isi"]
        if clean.startswith(("'=", "'+", "'-", "'@")):
            clean = clean[1:]
        check(clean == item["isi"] and clean == " ".join(clean.split())
              and int(row["bintang"]) == item["bintang"]
              and row["tanggal_date"] == item["tanggal"][:10]
              and row["sentimen"] == item["sentimen"], "Isi web berbeda dari arsip")
    check(n == data["total_review"], "Total berbeda")
    check(data["periode"] == {"mulai": str(min(dates)), "selesai": str(max(dates))}, "Periode berbeda")
    check(abs(sum(int(r["bintang"]) for r in reviews)/n - data["rata_rata_bintang"]) <= 0.00500001, "Rerata berbeda")
    for key, counts in [("distribusi_bintang", stars), ("distribusi_sentimen", sentiments),
                        ("responsivitas_developer", replies), ("frekuensi_kategori", Counter(t for _, t in pairs))]:
        check(counts == Counter(data[key]), "Ringkasan berbeda: " + key)
    changed = sum(r["isi"] != r["isi_sumber"] for r in reviews)
    return (f"{changed} dari {n} teks berubah setelah normalisasi  \n"
            f"**Lulus** | {now.isoformat(timespec='seconds')} (WITA)  \n"
            f"{n} ID unik · {len(pairs)} relasi topik · ulasan terakhir {max(dates)}  \n"
            f"{sentiments['Negatif']} negatif · {pending} negatif tanpa balasan · {replies['Ya']} dibalas (semua bintang)")


def report(message):
    print(message)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            print("### Pemeriksaan mutu ulasan\n", message, file=f)


def run():
    try:
        result = audit()
    except Exception:
        report("**Gagal** · Periksa keluaran dan log sebelum menerbitkan ulang.")
        raise
    report(result)


if __name__ == "__main__":
    run()
