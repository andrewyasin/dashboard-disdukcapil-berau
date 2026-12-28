"""Normalisasi leksikal ulasan Indonesia. Hanya varian yang dikenali diubah."""
import re
import unicodedata

# Bentuk tujuan di kiri. Jangan menebak kata dari jarak ejaan saja.
VARIAN = """
terbatas:twrbatas
segalanya:sglanya
isi:isiiii
terkirim:tersubmit
membuat:bikin
mencoba:nyoba
rumit:ribet
ditunggu:ditungguin
tertunda:ketunda
diberi:dikasih
tanggapannya:tanggapanya
terbuka:kebuka
menambah:nambah
menipu:nipu
memperbarui:memperbaharui
ke Dukcapil:kedukcapil
ulang pun:ulangpun
mengubah:merubah
ubah:rubah
slogan:selogan
tidak:gak gk ga nggak tdk nda nga ngk ngga ngak tdak
belum:blm
sudah:sdh udah udh sdah suda uda
yang:yg
untuk:utk untu
tetapi:tp tpi tapi
dengan:dgn dgan
dari:dri
saya:sy sya
saja:aja aj ajj
sangat:sgt sngt sngat sangt sgat sangatt sangat2
sekali:skali sakali bgt banget bangett
bisa:bsa bs bisaa
karena:krn karna krna
kalau:kalo klo klu
bagaimana:gimana gmna gimna gmn bgaimana
mengapa:knp knpa kenpa
apa:apaaa
apakah:apakh
dan:dn
atau:atw
juga:jg jga
masih:msh
lagi:lg lgi
dalam:dlm
menjadi:mjd
jadi:jd jdi
hanya:hny hnya cuman cmn cuma
tanpa:tnp
seperti:spt
tetap:ttp
terus:trus trusss
dapat:dpt
sampai:smpe smpai sampe
sekarang:skrg skg
dahulu:dlu
kemarin:kmarin kemrin kemaren
setelah:stelah setalah
padahal:pdhl pdhal padhal
mau:mw mao
tahu:tau
coba:cba
pakai:pake pke
dipakai:dipake
begini:gini bgini
begitu:bgitu begiti
terima kasih:terimakasih trimakasih trimakasi makasih maksih terimahkasi terimaksih teeimakasih mkasih trimasi
mantap:mantab mantav mantaps matap
mantap sekali:mantul
keren:kereen kereeen
oke:ok okeee
bagus:baguss
membantu:mmbantu mrmbantu
mempermudah:mempermuda
memuaskan:memuaskn
terbaik:terbaiik
benar:bener
cepat:cepet
selalu:sellu selallu
semua:smua
semoga:moga smeoga
atas:ats
selesai:slesai kelar
sehingga:sehiangga
semakin:smakin
penting:pnting
waktu:wktu
tanggal:tnggl
contoh:cth
orang:org
masyarakat:masy
orang tua:ortu
dekat:dkt
tinggal:tinggl
datang:dtg
memang:mmg
keterangan:kterangan
kantor:kntor
kecamatan:kecmtan
administrasi:admistrasi
administrator:admistrator
kependudukan:kependundukan
pelayanan:pelayananan
pelaksanaannya:pelaksanaanya
pengguna:penguna
urusan:ursan
mengurus:ngurus ngurua menurus
mengisi:ngisi
mengajukan:ngajukan
bertanya:nanya
menunggu:nunggu nungguin
tunggu:tnggu
suruh:srh sruh suru
antre:antri
antrean:antrian
mengantre:mengantri ngantri
proses:peroses
akta:akte
nomor:nomer
telepon:telefon tlp
tanda tangan:ttd
respons:respon
responsnya:responnya
merespons:merespon
staf:staff
izin:ijin
dokumen:documen
sistematis:systematis
sistem:system
aplikasi:apk apl applikasi amplikasi aplikas
aplikasinya:apknya aplikasix applikasinya aplksinya
registrasi:regestrasi regostrasi
verifikasi:verivikasi verikasi
verifikasinya:ferivikasinya
masuk:msuk
login:loginn
kata sandi:pasword password
email:imel
error:eror
loading:loding
update:updet updete apdet updatr updute abdate
upgrade:upgarde
unduh:donloat
mengunduh:mendonloat mendownload
diunduh:didonwload
diunggah:diupload
instal:intstal install
uninstall:uninstal
pembaruan:pembaharuan
perbarui:perbaharui
memperbaikinya:memberbaikinya
di rumah:dirumah
di luar:diluar
di dalam:didalam
di sini:disini
di mana:dimana dimna
di saat:disaat
di masa:dimasa
ke sana:kesana
ke depan:kedepan
ke depannya:kedepannya kedepanya
ke kantor:kekantor
ke kantornya:kekantornya
ke server:keserver
berkualitas:berkualias
transparan:transparant
pandemi:pandemy
paspor:pasport
berkali-kali:berkalikali
berminggu-minggu:berminggu2
berulang-ulang:berulang2
berulang kali:berulangkali
jauh-jauh:jauh2
lama-lama:lama2
surat-surat:surat2
dokumen-dokumen:dokumen2
data-data:data2
mana-mana:mana2
repot-repot:repot2
bagus-bagus:bagus2
bapak-bapak:bapak2
dinas-dinas:dinas2
semoga:moga2
kalian:dangkita
portal:fortal
benar-benar:bujuran
kuberi:kubarri
pakai otak:ngotak
Disdukcapil:calik capil disdukcapil diskucapil disdukcspil didukcapil disdikcapil
Dukcapil:dukcapil
Berau:berau
Indonesia:indonesia
Tanjung:tanjung
Samarinda:samarinda
Sulawesi:sulawesi
Segah:segah
WhatsApp:whatsapp wa
Android:android androit
iPhone:iphone
iOS:ios
Play Store:playstore
App Store:appstore
e-KTP:ektp
KTP-nya:ktpnya
"""
WORDS = {}
for line in VARIAN.strip().splitlines():
    target, variants = line.split(":")
    for word in variants.split():
        WORDS[word] = target
for abbr in "OTP KTP KK NIK KIA SIAK HP SMS PDF JPG RT UI CS RS".split():
    WORDS[abbr.lower()] = abbr


def token(match):
    raw = match.group()
    s = raw.lower()
    if s in WORDS:
        out = WORDS[s]
    elif re.fullmatch(r"ma+nta+[pb]+", s):
        out = "mantap"
    elif re.fullmatch(r"mantul+", s):
        out = "mantap sekali"
    elif re.fullmatch(r"\d+(?:hari|bulan|tahun|bintang)", s):
        out = re.sub(r"(\d+)", r"\1 ", s)
    else:
        return raw
    if raw[:1].isupper() and not out.startswith("e-"):
        return out[0].upper() + out[1:]
    return out


# Pertahankan huruf semua bahasa, angka, tanda baca dan simbol bermakna.
_HIASAN = re.compile(
    r"[0-9#*]\ufe0f?\u20e3|(?<!\w)[:;=][-^']?[)(DPp/](?!\w)|<3(?!\d)|"
    r"[\U0001f000-\U0001faff\U000e0020-\U000e007f"
    r"\u2190-\u21ff\u2300-\u23ff\u2500-\u27ff\u2b00-\u2bff"
    r"\u200b-\u200d\u20e3\ufe0e\ufe0f\u00a9\u00ae\u2122\u2022*_#]+"
)


def bersihkan_hiasan(s):
    s = _HIASAN.sub(" ", s)
    s = re.sub(r"([!?.,;:])\1+", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s if any(c.isalnum() for c in s) else ""


def normalisasi(teks):
    if not isinstance(teks, str):
        return teks
    s = bersihkan_hiasan(unicodedata.normalize("NFC", teks))
    if teks.isupper() and len(teks.split()) >= 4:
        s = re.sub(r"\b[A-Z]{4,}\b", lambda m: m[0].lower(), s)
    s = re.sub(r"[𝘈-𝙯]+", lambda m: unicodedata.normalize("NFKC", m[0]), s)
    s = re.sub(r"\bdi launching\b", "diluncurkan", s, flags=re.I)
    s = re.sub(r"\b(?:d|di) spelekan\b", "disepelekan", s, flags=re.I)
    s = re.sub(r"\b\w+\b", token, s)
    for pattern, target in (
        (r"kala anak ku(?= benar-benar)", "kalau anakku"),
        (r"di update", "diperbarui"), (r"di upload", "diunggah"),
        (r"disduk (?:capil|Disdukcapil)", "Disdukcapil"),
        (r"dicapil", "di Disdukcapil"),
        (r"token(?= via SMS)", "OTP"), (r"e[- ]ktp", "e-KTP"),
        (r"di ?play ?store", "di Play Store"), (r"terimah? kasi[h]?", "terima kasih"),
        (r"trima kasih", "terima kasih"), (r"ber manfaat", "bermanfaat"),
        (r"no\.? (?=hp|kk|wa|whatsapp|registrasi|telepon|nik)", "nomor "),
        (r"g (?=bisa|ada|kebagian)", "tidak "), (r"k (?=kantor|nomor)", "ke "),
        (r"d (?=berau|luar|sulawesi|disdukcapil|rumah|kantor)", "di "),
        (r"(?:di|d) (?=isi|buka|balas|suruh|perhatikan|pakai|urus|tolong|kirim|gunakan|coba|buat)", "di"),
        (r"tidak (?:ad|da)", "tidak ada"),
        (r"berkali kali", "berkali-kali"), (r"bolak balik", "bolak-balik"),
        (r"lama lama", "lama-lama"), (r"berhari hari", "berhari-hari"),
        (r"gara gara", "gara-gara"), (r"ditindak lanjuti", "ditindaklanjuti"),
    ):
        s = re.sub(r"\b" + pattern + r"\b", lambda m: target[0].upper() + target[1:]
                   if m[0][0].isupper() and target != "e-KTP" else target, s, flags=re.I)
    s = re.sub(r"\b(sangat|yang) membatu\b", r"\1 membantu", s, flags=re.I)
    s = re.sub(r"\b(aplikasi|data|proses|layanan|pelayanan|dokumen|berkas|akun|nama|nomor|sistem|status|fitur|solusi|kendala|urusan|versi|respons|kode|sandi|verifikasi|registrasi|update|masalah|tampilan|alamat|petugas|cara|waktu) (?:nya|ny)\b", r"\1nya", s, flags=re.I)
    s = re.sub(r"\s+([.,!?;:])", r"\1", s)
    s = re.sub(r"([,;!?])(?=[^\W\d_])", r"\1 ", s)
    s = re.sub(r"(?<=[a-z])\.(?=[a-z]{2})", ". ", s)
    return re.sub(r"(^|[.!?]\s+)(?!e-KTP|iPhone|iOS)([a-z])", lambda m: m[1]+m[2].upper(), s)
