"""
Scraping ulasan aplikasi Disdukcapil Berau dari Google Play Store.
Dijalankan otomatis berkala oleh GitHub Actions.

Output (semua di folder docs/):
  - data.json            : agregat untuk dashboard web dan seluruh ulasan bersih
  - reviews.csv          : SEMUA ulasan, satu baris per ulasan (untuk Power BI)
  - review_kategori.csv  : tabel jembatan ulasan -> kategori (satu ulasan bisa banyak kategori)
  - kategori_lengkap.csv : sama, tetapi membawa atribut ulasan (untuk Looker Studio)

Catatan privasi: nama pengguna TIDAK diekspor ke CSV.
reviews.csv bersifat akumulatif: ulasan yang sudah pernah terambil tetap disimpan
walaupun nanti dihapus pengguna dari Play Store.
"""

if __package__:
    from .normalisasi import normalisasi
else:
    from normalisasi import normalisasi

import json
import os
from collections import Counter
from datetime import datetime, timezone, timedelta

import pandas as pd

import unicodedata
import re

# Pertahankan aturan induk dari ekspor produksi 19 November untuk seri historis.
KATEGORI_KEYWORDS = {
    "KTP / e-KTP": ["ktp", "e-ktp", "ktp digital", "kartu tanda penduduk", "nik"],
    "Akta Kelahiran": ["akta", "akte", "kelahiran", "lahir", "bayi", "anak"],
    "Kartu Keluarga": ["kk", "kartu keluarga", "anggota", "rumah tangga"],
    "Kecepatan Proses": [
        "lama", "lambat", "cepat", "lelet", "tunggu", "antri", "antre", "mengantre",
        "proses", "menunggu", "nunggu", "instan", "segera", "kilat",
    ],
    "Kemudahan Aplikasi": [
        "mudah", "susah", "ribet", "rumit", "bingung", "sulit", "gampang",
        "simpel", "fitur", "menu", "tampilan", "navigasi", "ux",
        "memudahkan", "mempermudah", "permudah", "dimudahkan",
    ],
    "Error / Bug": [
        "error", "crash", "bug", "tidak bisa", "gagal", "force close",
        "loading", "macet", "blank", "kosong", "masalah", "kendala", "eror",
    ],
    "Pelayanan": [
        "pelayanan", "petugas", "staff", "layanan", "respon",
        "bantuan", "admin", "cs", "customer service", "call center",
    ],
    "Dokumen": ["dokumen", "berkas", "persyaratan", "syarat", "upload", "unggah", "diunggah", "foto", "scan", "file"],
    "Pujian Umum": [
        "bagus", "baik", "mantap", "keren", "membantu", "top", "hebat",
        "sangat baik", "terbaik", "solusi", "inovasi", "bermanfaat", "rekomendasi",
    ],
    "Login / Akun": [
        "login", "akun", "daftar", "registrasi", "kata sandi", "password",
        "gagal masuk", "susah masuk", "sulit masuk", "tidak bisa masuk",
    ],
    "Update / Versi": ["update", "versi", "perbarui", "pembaharuan", "pembaruan"],
    "Keluhan Umum": [
        "jelek", "buruk", "payah", "parah", "kecewa", "receh", "tidak bagus",
        "tidak baik", "tidak puas", "becus",
    ],
}

# Kategori yang bermakna positif: tidak boleh terpicu bila didahului negasi
KATEGORI_POSITIF = {"Pujian Umum"}
NEGASI = r"(?:tidak|tak|kurang|belum|gak|ga|nggak|bukan|kok)"


def _pola(kw: str) -> re.Pattern:
    """Kata <=3 huruf dicocokkan utuh (hindari 'nik' di 'elektronik', 'top' di 'stop').
    Kata lebih panjang dicocokkan dari awal kata, sehingga 'proses' tetap cocok
    dengan 'prosesnya'."""
    esc = re.escape(kw)
    if len(kw) <= 3:
        return re.compile(rf"\b{esc}\b")
    return re.compile(rf"\b{esc}")


def _pola_negasi(kw: str) -> re.Pattern:
    return re.compile(rf"\b{NEGASI}\s+(?:\w+\s+)?{re.escape(kw)}")


POLA = {k: [(_pola(kw), _pola_negasi(kw)) for kw in kws] for k, kws in KATEGORI_KEYWORDS.items()}


def daftar_kategori(teks) -> list:
    if not isinstance(teks, str) or not teks.strip():
        return ["Lainnya"]
    t = teks.lower()
    hasil = []
    for kat, pola_list in POLA.items():
        for p, p_neg in pola_list:
            if p.search(t):
                if kat in KATEGORI_POSITIF and p_neg.search(t):
                    continue
                hasil.append(kat)
                break
    return hasil if hasil else ["Lainnya"]


def kategorisasi(teks) -> str:
    return ", ".join(daftar_kategori(teks))



def rincian(induk, isi, rating):
    """Satu rincian per pasangan ID dan topik induk. Prioritas aturan dari atas."""
    if induk not in {"Pujian Umum", "Keluhan Umum", "Lainnya"}:
        return induk
    t = unicodedata.normalize("NFKC", str(isi)).lower()
    def ada(pola):
        return re.search(pola, t) is not None
    if induk == "Keluhan Umum":
        if ada("kelurahan|kecamatan"): return "Pilihan wilayah"
        if ada("verifi|verika"): return "Verifikasi tertunda"
        if ada("login|masuk|registrasi|daftar"): return "Akses akun"
        if ada("buka|pakai|gunakan"): return "Akses aplikasi"
        if ada("petugas|layanan|respon"): return "Layanan petugas"
        return "Tanpa rincian"
    if induk == "Pujian Umum":
        if ada(r"\b(tapi|tp|tetapi|namun|sayang|cuma|gagal|susah|kendala|kecewa|mengecewakan)\b|tidak bisa|kurang (baik|puas)") or rating <= 2:
            return "Umpan balik campuran"
        if ada(r"(belum|blm|baru).{0,18}(coba|unduh|download)|semoga (bisa |dapat )?(membantu|bermanfaat)"):
            return "Harapan manfaat aplikasi"
        if ada("rumah|jarak|jauh|keluar kota|luar daerah|datang|bolak.balik|antri|antre"): return "Akses jarak jauh"
        if ada("cepat|kilat|efisien|hemat waktu|fast respon"): return "Kecepatan"
        if ada("mudah|gampang|praktis|simple|simpel"): return "Kemudahan"
        if ada("layanan|petugas|respon|admin"): return "Mutu layanan"
        if ada("bantu|manfaat|berguna|solusi"): return "Manfaat"
        if ada("inovasi|terobosan|kreatif"): return "Inovasi"
        if ada("terima.?kasih|makasih"): return "Terima kasih"
        return "Tanpa aspek khusus"
    if ada("verifikasi|verivikasi|verikasi"): return "Waktu verifikasi"
    if ada("iphone|android|app store|ios\\b"): return "Kompatibilitas perangkat"
    if ada("daerah|seluruh indonesia|samarinda|kota lain"): return "Wilayah layanan"
    if ada("pindah alamat"): return "Perubahan alamat"
    if ada("updet|updat|upgard|upgrade"): return "Kendala pembaruan"
    if ada("download|donwload|unduh|instal"): return "Kendala instalasi"
    if ada("server|online|maint|terhubung"): return "Ketersediaan server"
    if ada("masuk|login"): return "Kendala masuk"
    if ada("save"): return "Penyimpanan data"
    if ada("buka|pakai"): return "Aplikasi tidak terbuka"
    if ada("dipersulit|pempersulit|pusing"): return "Kesulitan penggunaan"
    if ada("data pribadi"): return "Akses data pribadi"
    if ada("whatsapp"): return "Kanal WhatsApp"
    if ada("coba|cba "): return "Tahap uji pengguna"
    if ada("kasih|makasih|m  ?kasih|alhamdulillah|teeimakasih"): return "Ucapan terima kasih"
    if ada("bantu|membatu|berguna|lebih muda|simple|mempermuda"): return "Manfaat / kemudahan"
    if ada("maju|sukses|dukung|berkarya"): return "Dukungan dan saran"
    if ada("mant|mata+p|memuaskan|bagus|good|nice|best|jos|terbai|kereen|sip|puas|suka|senang|recom|membahagiakan|^ok"): return "Penilaian positif singkat"
    if not ada(r"\w"): return "Reaksi emoji / simbol"
    return "Topik tidak teridentifikasi"


def aman(teks):
    if not isinstance(teks, str):
        return teks
    teks = unicodedata.normalize("NFC", teks)
    teks = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]", "", teks)
    teks = re.sub(r"\s+", " ", teks).strip()
    teks = re.sub(r"(?i)[\w.+-]+@[\w.-]+|(?:https?://|www\.)\S+|(?:\+?\d[\s().-]*){8,}", "[disamarkan] ", teks).strip()
    teks = " ".join(teks.split())
    return "'" + teks if teks.startswith(("=", "+", "-", "@")) else teks



# ── KONFIGURASI ──────────────────────────────────────────────────────────────
APP_ID = "com.disdukcapil.berau"
OUT_DIR = "docs"
OUTPUT_PATH = f"{OUT_DIR}/data.json"
REVIEWS_CSV = f"{OUT_DIR}/reviews.csv"
KATEGORI_CSV = f"{OUT_DIR}/review_kategori.csv"
KATEGORI_LENGKAP_CSV = f"{OUT_DIR}/kategori_lengkap.csv"
MAX_REVIEWS = 1000 if datetime.now(timezone.utc).hour == 18 or os.environ.get("GITHUB_EVENT_NAME") != "schedule" else 100
WITA = timezone(timedelta(hours=8))

def label_sentimen(score: int) -> str:
    """Sentimen berbasis rating bintang (BUKAN analisis teks)."""
    if score >= 4:
        return "Positif"
    if score == 3:
        return "Netral"
    return "Negatif"


def sanitize_for_json(obj):
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_for_json(v) for v in obj]
    if isinstance(obj, float) and (pd.isna(obj) or obj in (float("inf"), float("-inf"))):
        return None
    if not isinstance(obj, (list, dict)) and pd.isna(obj):
        return None
    return obj


def bangun_tabel_ulasan(df: pd.DataFrame) -> pd.DataFrame:
    """Ubah hasil scraping mentah menjadi tabel ulasan bersih (tanpa nama pengguna)."""
    out = pd.DataFrame()
    out["review_id"] = df["reviewId"]
    out["tanggal"] = pd.to_datetime(df["at"], errors="coerce")
    out["bintang"] = df["score"].astype(int)
    out["sentimen"] = out["bintang"].apply(label_sentimen)
    out["kategori"] = df["content"].apply(kategorisasi)
    out["isi"] = df["content"].str.replace(r"\s+", " ", regex=True).str.strip()
    out["jumlah_kata"] = out["isi"].str.split().str.len()
    out["likes"] = df["thumbsUpCount"].fillna(0).astype(int)
    out["versi"] = df["reviewCreatedVersion"]
    out["ada_balasan"] = df["replyContent"].notna()
    out["tanggal_balasan"] = pd.to_datetime(df.get("repliedAt"), errors="coerce")
    out["hari_balas"] = (out["tanggal_balasan"] - out["tanggal"]).dt.total_seconds() / 86400
    out["hari_balas"] = out["hari_balas"].round(1)
    out["isi_balasan"] = df["replyContent"]
    out["tahun"] = out["tanggal"].dt.year
    return out


def lengkapi_turunan(df: pd.DataFrame) -> pd.DataFrame:
    """Hitung ulang SEMUA kolom turunan dari kolom dasar (isi, bintang, tanggal, ada_balasan).
    Dipanggil setelah penggabungan arsip, sehingga ulasan lama otomatis mengikuti kamus
    kategori terbaru dan kolom baru selalu terisi."""
    df = df.copy()
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce", format="mixed")
    df["tanggal_balasan"] = pd.to_datetime(df["tanggal_balasan"], errors="coerce", format="mixed")
    df["ada_balasan"] = df["ada_balasan"].astype(bool)
    df["sentimen"] = df["bintang"].astype(int).apply(label_sentimen)
    for col in ["isi", "isi_balasan"]:
        df[col] = df[col].map(aman)
    df["isi_sumber"] = df["isi"]
    df["isi"] = df["isi_sumber"].map(normalisasi).map(aman)
    durasi = (df["tanggal_balasan"] - df["tanggal"]).dt.total_seconds() / 86400
    df["hari_balas"] = durasi.where(durasi.ge(0) & df["ada_balasan"]).round(3)
    df["kategori"] = df["isi"].apply(kategorisasi)
    df["jumlah_kata"] = df["isi"].fillna("").str.split().str.len()
    # Saring sebelum menghitung seluruh metrik, termasuk bintang dan topik.
    df = df.loc[df["jumlah_kata"].gt(0)].copy()
    df["tahun"] = df["tanggal"].dt.year
    # Kolom ramah Looker Studio: tanggal murni, awal bulan, dan penanda numerik 1/0
    df["tanggal_date"] = df["tanggal"].dt.strftime("%Y-%m-%d")
    df["bulan"] = df["tanggal"].dt.strftime("%Y-%m-01")
    df["status_balasan"] = df["ada_balasan"].map({True: "Dibalas", False: "Belum dibalas"})
    df["dibalas"] = df["ada_balasan"].astype(int)
    df["is_positif"] = (df["sentimen"] == "Positif").astype(int)
    df["is_negatif"] = (df["sentimen"] == "Negatif").astype(int)
    df["skor_sentimen"] = df["is_positif"] - df["is_negatif"]  # rata-ratanya = net sentiment
    df["negatif_dibalas"] = ((df["sentimen"] == "Negatif") & df["ada_balasan"]).astype(int)
    kolom = [
        "review_id", "tanggal", "tanggal_date", "bulan", "tahun", "bintang", "sentimen",
        "is_positif", "is_negatif", "skor_sentimen", "kategori", "isi", "jumlah_kata",
        "likes", "versi", "ada_balasan", "status_balasan", "dibalas", "negatif_dibalas",
        "tanggal_balasan", "hari_balas", "isi_balasan", "isi_sumber",
    ]
    return df[kolom]


def tabel_kategori_lengkap(df: pd.DataFrame) -> pd.DataFrame:
    """Satu baris per (ulasan, kategori), lengkap dengan atribut ulasan.
    Dipakai sebagai sumber data tersendiri di Looker Studio (tanpa perlu relasi/blend)."""
    out = df[["review_id", "kategori", "tanggal_date", "bulan", "tahun", "bintang",
              "sentimen", "is_positif", "is_negatif", "dibalas"]].copy()
    out["kategori"] = out["kategori"].str.split(", ")
    out = out.explode("kategori")
    out["kategori_induk"] = out["kategori"]
    out["kategori"] = [rincian(k, t, b) for k, t, b in zip(out.kategori, df.loc[out.index, "isi"], out.bintang)]
    assert len(out) and not out.duplicated(["review_id", "kategori"]).any()
    return out.reset_index(drop=True)


def gabung_dengan_arsip(baru: pd.DataFrame) -> pd.DataFrame:
    """Gabungkan dengan reviews.csv lama agar ulasan yang pernah terambil tidak hilang."""
    arsip_berteks = set()
    if os.path.exists(REVIEWS_CSV):
        lama = pd.read_csv(REVIEWS_CSV, encoding="utf-8-sig", keep_default_na=False, dtype={"review_id": str, "versi": str})  # tahan BOM maupun tanpa BOM
        if "isi_sumber" in lama:
            lama["isi"] = lama["isi_sumber"]
        arsip_berteks = set(lama.loc[lama["isi"].map(normalisasi).ne(""), "review_id"])
        lama = lama[[c for c in baru.columns if c in lama.columns]]  # hanya kolom dasar yang sama
        gabung = pd.concat([lama, baru], ignore_index=True)
        gabung["tanggal"] = pd.to_datetime(gabung["tanggal"], errors="raise", format="mixed")
        gabung = gabung.sort_values("tanggal", kind="stable").drop_duplicates("review_id", keep="last")
    else:
        gabung = baru
    gabung = lengkapi_turunan(gabung)
    if gabung.empty or arsip_berteks.difference(gabung["review_id"]):
        raise ValueError("Arsip ulasan berteks tidak lengkap")
    return gabung.sort_values(["tanggal", "review_id"], ascending=[False, True]).reset_index(drop=True)


def cek_normalisasi() -> None:
    # Cegah publikasi jika padanan utama atau batas kata berubah.
    for sumber, hasil in (
        ("Aq cape", "saya lelah"),
        ("tidak membuat cape antre", "tidak membuat lelah antre"),
        ("Aq, bantu donk.", "saya bantu"),
        ("DONK.,", ""),
        ("pelayanan calik", "pelayanan disdukcapil"),
        ("disduk capil", "disdukcapil"),
        ("dangkita", "kalian"),
        ("fortal pengaduan", "portal pengaduan"),
        ("bujuran kubarri", "benar-benar kuberi"),
        ("token via SMS", "otp via sms"),
        ("reset token", "reset token"),
        ("👍🏻🙏🏽🤦‍♀️", ""),
        ("⭐️⭐️⭐️", ""),
        ("#Berau 👍", "berau"),
        ("Bagus👍sekali!!! 😊", "bagus sekali!"),
        ("Versi 4.0.0 👍", "versi 4 0 0"),
        ("Portal :) ❤️", "portal"),
        ("tidak ngotak", "tidak pakai otak"),
    ):
        if normalisasi(sumber) != hasil or normalisasi(hasil) != hasil:
            raise ValueError(f"Periksa normalisasi: {sumber!r}")


def main() -> None:
    cek_normalisasi()
    from google_play_scraper import Sort, app, reviews  # impor di sini agar fungsi lain bisa diuji offline

    now_wita = datetime.now(WITA)
    print(f"[{now_wita.strftime('%Y-%m-%d %H:%M WITA')}] Mulai scraping aplikasi: {APP_ID}")
    os.makedirs(OUT_DIR, exist_ok=True)

    if MAX_REVIEWS == 100 and os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH, encoding="utf-8") as f:
            info = json.load(f)["app_info"]
    else:
        info = app(APP_ID, lang="id", country="id")
    # Pengambilan rutin tetap ringan. Pemindaian lengkap juga mencari
    # komentar lama yang tidak muncul pada urutan terbaru berbahasa Indonesia.
    result, _ = reviews(
        APP_ID, lang="id", country="id", sort=Sort.NEWEST,
        count=MAX_REVIEWS, filter_score_with=None,
    )
    if not result:
        raise ValueError("Pengambilan utama kosong")
    if MAX_REVIEWS > 100:
        import time
        seen = {r["reviewId"] for r in result}
        queries = [("en", Sort.NEWEST, None)]
        for lang in ("id", "en"):
            queries.append((lang, Sort.MOST_RELEVANT, None))
            queries.extend((lang, Sort.NEWEST, b) for b in range(1, 6))
        for lang, order, stars in queries:
            time.sleep(1)
            try:
                extra, _ = reviews(APP_ID, lang=lang, country="id", sort=order,
                                   count=MAX_REVIEWS, filter_score_with=stars)
            except Exception as err:
                print(f"::warning::Permintaan tambahan {lang}/{order}/{stars}: {type(err).__name__}")
                continue
            ids = {r["reviewId"] for r in extra}
            print(f"{lang}/{order}/{stars}: {len(extra)} baris, {len(ids - seen)} ID tambahan")
            seen.update(ids)
            result.extend(extra)
    mentah = pd.DataFrame(result)
    print(f"Berhasil mengambil {len(mentah)} review mentah")

    if mentah.empty or "reviewId" not in mentah:
        raise ValueError("Google Play tidak memberikan data. Arsip dipertahankan.")
    mentah["content"] = mentah["content"].map(aman)
    mentah = mentah[mentah["content"].fillna("").ne("")]
    mentah = mentah.sort_values("at", ascending=False, kind="stable").drop_duplicates("reviewId")
    print(f"{len(mentah)} ID berteks setelah pembersihan")

    # ── Tabel ulasan (akumulatif) + tabel jembatan kategori ───────────────
    if mentah.empty:
        raise ValueError("Tidak ada ulasan berisi teks")
    df = gabung_dengan_arsip(bangun_tabel_ulasan(mentah))
    if df.review_id.isna().any() or not df.review_id.is_unique or df.tanggal.isna().any() or not df.bintang.between(1, 5).all():
        raise ValueError("Validasi ID, tanggal, atau bintang gagal")
    total_n = len(df)
    print(f"Data bersih (akumulatif): {total_n} review")

    df.to_csv(REVIEWS_CSV, index=False, encoding="utf-8")  # UTF-8 polos tanpa BOM: aman untuk Google Sheets/Looker Studio
    jembatan = (
        df[["review_id", "kategori"]]
        .assign(kategori=lambda d: d["kategori"].str.split(", "))
        .explode("kategori")
    )
    jembatan.to_csv(KATEGORI_CSV, index=False, encoding="utf-8")
    tabel_kategori_lengkap(df).to_csv(KATEGORI_LENGKAP_CSV, index=False, encoding="utf-8")

    # ── Agregat untuk data.json (skema sama seperti sebelumnya) ───────────
    distribusi_bintang = (
        df["bintang"].value_counts().sort_index().reindex(range(1, 6), fill_value=0).to_dict()
    )
    distribusi_sentimen = df["sentimen"].value_counts().to_dict()

    tren_tahun = df.groupby(["tahun", "sentimen"]).size().unstack(fill_value=0).sort_index()
    tren_per_tahun = [
        {
            "tahun": int(tahun),
            "Positif": int(row.get("Positif", 0)),
            "Netral": int(row.get("Netral", 0)),
            "Negatif": int(row.get("Negatif", 0)),
        }
        for tahun, row in tren_tahun.iterrows()
        if not pd.isna(tahun)
    ]
    avg_bintang_per_tahun = (
        df.dropna(subset=["tahun"]).groupby("tahun")["bintang"].mean().round(2).to_dict()
    )
    avg_bintang_per_tahun = {int(k): v for k, v in avg_bintang_per_tahun.items()}

    freq_kategori = dict(Counter(jembatan["kategori"]).most_common())
    responsivitas = {
        "Ya": int(df["ada_balasan"].sum()),
        "Tidak": int((~df["ada_balasan"]).sum()),
    }

    sample = df[["isi", "bintang", "tanggal", "likes", "versi", "sentimen", "isi_sumber"]].copy()
    sample["isi"] = sample["isi"].str.replace(r"^'(?=[=+@-])", "", regex=True)
    sample["isi_sumber"] = sample["isi_sumber"].str.replace(r"^'(?=[=+@-])", "", regex=True)
    sample["versi"] = sample["versi"].fillna("").astype(str)
    sample["tanggal"] = sample["tanggal"].dt.strftime("%Y-%m-%dT%H:%M:%S")
    sample = sample.astype(object).where(pd.notnull(sample), None)
    sample_reviews = sample.rename(columns={"isi": "isi"}).to_dict(orient="records")

    output = {
        "last_updated": now_wita.isoformat(),
        "app_info": {
            "title": info.get("title"),
            "developer": info.get("developer"),
            "score": round(info.get("score") or 0, 2),
            "ratings": info.get("ratings"),
            "version": info.get("version"),
            "installs": info.get("installs"),
        },
        "periode": {
            "mulai": df["tanggal"].min().strftime("%Y-%m-%d"),
            "selesai": df["tanggal"].max().strftime("%Y-%m-%d"),
        },
        "total_review": total_n,
        "rata_rata_bintang": round(df["bintang"].mean(), 2) if total_n else 0,
        "distribusi_bintang": distribusi_bintang,
        "distribusi_sentimen": distribusi_sentimen,
        "tren_per_tahun": tren_per_tahun,
        "avg_bintang_per_tahun": avg_bintang_per_tahun,
        "frekuensi_kategori": freq_kategori,
        "responsivitas_developer": responsivitas,
        "versi_topik": "2.1",
        "sample_reviews": sample_reviews[:20],
        "reviews": sample_reviews,
    }
    output = sanitize_for_json(output)
    if os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH, encoding="utf-8") as f:
            prev = json.load(f)
        kosong = sum(not normalisasi(item.get("isi_sumber", item["isi"])) for item in prev.get("reviews", []))
        if total_n < prev["total_review"] - kosong:
            raise ValueError("Jumlah arsip turun")
        if all(prev.get(k) == v for k, v in output.items() if k != "last_updated") and prev.get("last_updated", "")[:10] == now_wita.date().isoformat():
            output["last_updated"] = prev["last_updated"]
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, allow_nan=False)

    if __package__:
        from .quality import run
    else:
        from quality import run
    run()
    print(f"Selesai. Ditulis: {OUTPUT_PATH}, {REVIEWS_CSV}, {KATEGORI_CSV}, {KATEGORI_LENGKAP_CSV}")


if __name__ == "__main__":
    main()
