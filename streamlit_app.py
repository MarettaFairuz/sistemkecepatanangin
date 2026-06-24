import streamlit as st
import pandas as pd
import numpy as np
import json
import base64
import plotly.express as px
from datetime import time, date

st.set_page_config(
    page_title="Sistem Informasi Potensi Angin Kencang",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================
# LOAD DATA
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv("final_web_data (2).csv")

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce"
    )

    df = df.dropna(subset=["datetime"])

    df["windspeed_mean"] = pd.to_numeric(df["windspeed_mean"], errors="coerce")
    df["prob_gust_percent"] = pd.to_numeric(df["prob_gust_percent"], errors="coerce")

    # membersihkan nilai error sensor seperti 9999
    df["windspeed_clean"] = df["windspeed_mean"].where(df["windspeed_mean"] < 60)

    df = df.sort_values("datetime").reset_index(drop=True)

    return df

df = load_data()

# =========================
# LOAD MODEL
# =========================
@st.cache_data
def load_model():
    with open("model_regresi_logistik_angin (1).json") as f:
        return json.load(f)

model_params = load_model()

# =========================
# LOGO
# =========================
def img64(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return None

def logo_html(logo_data, label):
    if logo_data is not None:
        return f'<img src="data:image/png;base64,{logo_data}" class="logo-box">'
    return f'<div class="logo-box logo-fallback">{label}</div>'

logo_bmkg = img64("logo_bmkg.png")
logo_upn = img64("logo_upn.png")

# =========================
# STYLE
# =========================
st.markdown("""
<style>
[data-testid="stSidebar"] {display:none;}

.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(56,189,248,0.22), transparent 28%),
        radial-gradient(circle at 90% 90%, rgba(34,197,94,0.18), transparent 30%),
        linear-gradient(135deg, #020617, #07111f, #0f172a);
    color: #f8fafc;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

.hero {
    background: linear-gradient(135deg, rgba(15,23,42,0.96), rgba(8,47,73,0.84));
    padding: 34px 42px;
    border-radius: 28px;
    border: 1px solid rgba(148,163,184,0.25);
    box-shadow: 0 18px 48px rgba(0,0,0,0.35);
}

.logo-box {
    width: 105px;
    height: 105px;
    background: white;
    border-radius: 22px;
    padding: 12px;
    object-fit: contain;
}

.logo-fallback {
    display:flex;
    align-items:center;
    justify-content:center;
    color:#0f172a;
    font-weight:900;
    font-size:22px;
}

.hero-title {
    text-align: center;
    font-size: 44px;
    font-weight: 900;
    color: white;
    line-height: 1.2;
}

.hero-subtitle {
    text-align: center;
    font-size: 18px;
    color: #bae6fd;
    margin-top: 10px;
}

.wind-line {
    height: 4px;
    background: linear-gradient(90deg, transparent, #38bdf8, #22c55e, transparent);
    border-radius: 999px;
    margin: 24px 0;
}

.panel {
    background: rgba(15,23,42,0.88);
    padding: 28px;
    border-radius: 24px;
    border: 1px solid rgba(148,163,184,0.24);
    box-shadow: 0 12px 35px rgba(0,0,0,0.25);
    margin-bottom: 24px;
}

.status-card {
    padding: 28px;
    border-radius: 24px;
    margin-top: 18px;
    margin-bottom: 18px;
}

.status-aman {
    background: linear-gradient(135deg, rgba(34,197,94,0.28), rgba(5,150,105,0.18));
    border-left: 8px solid #22c55e;
}

.status-waspada {
    background: linear-gradient(135deg, rgba(234,179,8,0.30), rgba(202,138,4,0.18));
    border-left: 8px solid #eab308;
}

.status-bahaya {
    background: linear-gradient(135deg, rgba(239,68,68,0.32), rgba(185,28,28,0.20));
    border-left: 8px solid #ef4444;
}

.status-title {
    font-size: 38px;
    font-weight: 900;
    margin-bottom: 8px;
}

.status-desc {
    font-size: 17px;
    color: #e5e7eb;
}

.summary-box {
    background: rgba(14,165,233,0.17);
    border-left: 7px solid #38bdf8;
    padding: 30px;
    border-radius: 22px;
    line-height: 1.8;
    font-size: 16px;
    color: #f8fafc;
}

.summary-box ul,
.summary-box ol {
    margin-top: 10px;
    padding-left: 24px;
}

.summary-box li {
    margin-bottom: 8px;
}

.small-note {
    color: #cbd5e1;
    font-size: 15px;
}

.admin-note {
    background: rgba(14,165,233,0.15);
    border-left: 6px solid #38bdf8;
    padding: 18px 22px;
    border-radius: 18px;
    color: #e0f2fe;
    margin-bottom: 18px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SESSION STATE
# =========================
if "page" not in st.session_state:
    st.session_state.page = "Masyarakat"

if "admin_login" not in st.session_state:
    st.session_state.admin_login = False

if "public_df" not in st.session_state:
    st.session_state.public_df = None

if "public_info" not in st.session_state:
    st.session_state.public_info = "Data historis default"

# =========================
# MENU TITIK TIGA
# =========================
_, menu_col = st.columns([10, 1])
with menu_col:
    with st.popover("⋮ Menu"):
        if st.button("Admin", use_container_width=True):
            st.session_state.page = "Admin"
            st.rerun()

# =========================
# HEADER
# =========================
st.markdown(f"""
<div class="hero">
    <div style="display:flex; align-items:center; justify-content:space-between; gap:24px;">
        {logo_html(logo_bmkg, "BMKG")}
        <div>
            <div class="hero-title">Sistem Informasi Potensi Angin Kencang</div>
            <div class="hero-subtitle">
                Informasi dini berbasis model Regresi Logistik pada data AWS Digi Surabaya
            </div>
            <div style="text-align:center; font-size:32px; color:#38bdf8; margin-top:12px;">
                〰 〰 〰
            </div>
        </div>
        {logo_html(logo_upn, "UPN")}
    </div>
</div>
<div class="wind-line"></div>
""", unsafe_allow_html=True)

# =========================
# FUNCTION
# =========================
def filter_data(df, sd, ed, start_time, end_time):
    return df[
        (df["datetime"].dt.date >= sd) &
        (df["datetime"].dt.date <= ed) &
        (df["datetime"].dt.hour >= start_time.hour) &
        (df["datetime"].dt.hour <= end_time.hour)
    ].copy()

def tanggal_tersedia(dataframe):
    return (
        dataframe["datetime"]
        .dt.date
        .dropna()
        .drop_duplicates()
        .sort_values()
        .tolist()
    )

def batas_kalender(dataframe, tambah_tahun=5):
    daftar_tanggal = tanggal_tersedia(dataframe)

    if len(daftar_tanggal) == 0:
        tahun_ini = date.today().year
        return date(tahun_ini, 1, 1), date(tahun_ini + tambah_tahun, 12, 31)

    tahun_awal = min(daftar_tanggal).year
    tahun_akhir = max(daftar_tanggal).year + tambah_tahun

    return date(tahun_awal, 1, 1), date(tahun_akhir, 12, 31)

def validasi_tanggal_dipilih(start_date, end_date, daftar_tanggal, sumber_data="data"):
    tanggal_valid = set(daftar_tanggal)

    if start_date > end_date:
        st.error("Tanggal mulai tidak boleh lebih besar dari tanggal akhir.")
        st.stop()

    if start_date not in tanggal_valid:
        st.warning(
            f"Tanggal mulai {start_date} belum tersedia pada {sumber_data}."
        )
        st.stop()

    if end_date not in tanggal_valid:
        st.warning(
            f"Tanggal akhir {end_date} belum tersedia pada {sumber_data}."
        )
        st.stop()

def format_angka(nilai, satuan=""):
    if pd.isna(nilai):
        return "-"
    return f"{float(nilai):.2f}{satuan}"

def nilai_aman(series):
    series = series.dropna()
    if series.empty:
        return "-"
    return series.mode().iloc[0]

def ambil_nilai(row, kolom, default="-"):
    nilai = row.get(kolom, default)
    if pd.isna(nilai):
        return default
    return nilai

def get_status_style(status):
    if status == "Aman":
        return "status-aman", "🟢 Kondisi Aman", "Potensi angin kencang relatif rendah."
    elif status == "Waspada":
        return "status-waspada", "🟡 Perlu Waspada", "Terdapat potensi angin kencang pada periode yang dipilih."
    elif status == "Bahaya":
        return "status-bahaya", "🔴 Berpotensi Bahaya", "Potensi angin kencang cukup tinggi dan perlu perhatian."
    else:
        return "status-waspada", "🟡 Status Belum Tersedia", "Data status belum tersedia pada periode yang dipilih."

def rekomendasi(status):
    if status == "Aman":
        return [
            "Aktivitas luar ruangan secara umum masih aman dilakukan.",
            "Tetap pantau kondisi cuaca karena perubahan angin dapat terjadi sewaktu-waktu.",
            "Pastikan benda ringan di luar ruangan tetap aman."
        ]
    elif status == "Waspada":
        return [
            "Kurangi aktivitas di area terbuka apabila angin mulai terasa kuat.",
            "Amankan benda ringan seperti spanduk, jemuran, pot tanaman, dan peralatan luar ruangan.",
            "Hindari berteduh di bawah pohon besar atau dekat baliho."
        ]
    elif status == "Bahaya":
        return [
            "Batasi aktivitas luar ruangan untuk sementara waktu.",
            "Hindari area rawan seperti pohon besar, baliho, atap rapuh, dan bangunan tidak kokoh.",
            "Ikuti informasi resmi dari BMKG atau pihak terkait."
        ]
    else:
        return [
            "Data status belum tersedia.",
            "Periksa kembali format data yang digunakan.",
            "Pastikan kolom probabilitas dan status terbaca dengan benar."
        ]

def kategori_status(prob):
    if pd.isna(prob):
        return "Tidak tersedia"
    if prob < 30:
        return "Aman"
    elif prob < 60:
        return "Waspada"
    else:
        return "Bahaya"

def kategori_beaufort(wind):
    if pd.isna(wind):
        return "Tidak tersedia"
    if wind < 0.5:
        return "Tenang"
    elif wind < 1.6:
        return "Udara ringan"
    elif wind < 3.4:
        return "Angin sepoi"
    elif wind < 5.5:
        return "Angin lemah"
    elif wind < 8.0:
        return "Angin sedang"
    elif wind < 10.8:
        return "Angin segar"
    elif wind < 13.9:
        return "Angin kuat"
    elif wind < 17.2:
        return "Angin kencang"
    elif wind < 20.8:
        return "Angin sangat kencang"
    elif wind < 24.5:
        return "Badai"
    elif wind < 28.5:
        return "Badai kuat"
    elif wind < 32.7:
        return "Badai sangat kuat"
    else:
        return "Topan"

def hitung_probabilitas_dari_model(uploaded_df):
    fitur = model_params.get("fitur", [])
    mean = np.array(model_params.get("mean", []), dtype=float)
    scale = np.array(model_params.get("scale", []), dtype=float)
    coef = np.array(model_params.get("coef", []), dtype=float)
    intercept = float(model_params.get("intercept", 0))

    fitur_lengkap = all(kolom in uploaded_df.columns for kolom in fitur)

    if not fitur_lengkap:
        return uploaded_df, False

    X = uploaded_df[fitur].apply(pd.to_numeric, errors="coerce")
    X = X.fillna(X.mean(numeric_only=True))

    scale = np.where(scale == 0, 1, scale)

    X_scaled = (X.values - mean) / scale
    z = intercept + np.dot(X_scaled, coef)
    prob = 1 / (1 + np.exp(-z))

    uploaded_df["prob_gust_percent"] = prob * 100
    uploaded_df["status"] = uploaded_df["prob_gust_percent"].apply(kategori_status)

    return uploaded_df, True

def proses_csv_admin(file_csv):
    uploaded_df = pd.read_csv(file_csv)

    if "datetime" not in uploaded_df.columns:
        st.error("CSV tidak sesuai. Kolom datetime tidak ditemukan.")
        st.stop()

    uploaded_df["datetime"] = pd.to_datetime(
        uploaded_df["datetime"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce"
    )

    uploaded_df = uploaded_df.dropna(subset=["datetime"])

    if uploaded_df.empty:
        st.error("CSV tidak memiliki data datetime yang valid.")
        st.stop()

    if "windspeed_mean" not in uploaded_df.columns and "windspeed_clean" in uploaded_df.columns:
        uploaded_df["windspeed_mean"] = uploaded_df["windspeed_clean"]

    if "windspeed_mean" not in uploaded_df.columns:
        uploaded_df["windspeed_mean"] = np.nan

    uploaded_df["windspeed_mean"] = pd.to_numeric(
        uploaded_df["windspeed_mean"],
        errors="coerce"
    )

    uploaded_df["windspeed_clean"] = uploaded_df["windspeed_mean"].where(
        uploaded_df["windspeed_mean"] < 60
    )

    hasil_prediksi_model = False

    if "prob_gust_percent" not in uploaded_df.columns or "status" not in uploaded_df.columns:
        uploaded_df, hasil_prediksi_model = hitung_probabilitas_dari_model(uploaded_df)

    if "prob_gust_percent" not in uploaded_df.columns:
        st.error(
            "CSV belum memiliki kolom prob_gust_percent, dan probabilitas tidak bisa dihitung "
            "karena kolom fitur model tidak lengkap."
        )
        st.stop()

    uploaded_df["prob_gust_percent"] = pd.to_numeric(
        uploaded_df["prob_gust_percent"],
        errors="coerce"
    )

    if uploaded_df["prob_gust_percent"].max(skipna=True) <= 1:
        uploaded_df["prob_gust_percent"] = uploaded_df["prob_gust_percent"] * 100

    if "status" not in uploaded_df.columns:
        uploaded_df["status"] = uploaded_df["prob_gust_percent"].apply(kategori_status)

    if "kategori_beaufort" not in uploaded_df.columns:
        uploaded_df["kategori_beaufort"] = uploaded_df["windspeed_clean"].apply(kategori_beaufort)

    uploaded_df["status"] = uploaded_df["status"].fillna("Tidak tersedia")
    uploaded_df["kategori_beaufort"] = uploaded_df["kategori_beaufort"].fillna("Tidak tersedia")

    uploaded_df = uploaded_df.sort_values("datetime").reset_index(drop=True)

    return uploaded_df, hasil_prediksi_model

def estimasi_wind_dari_beaufort(kategori):
    if pd.isna(kategori):
        return np.nan

    kategori = str(kategori).strip().lower()

    mapping = {
        "tenang": 0.3,
        "udara ringan": 1.0,
        "angin sepoi": 2.5,
        "angin lemah": 4.5,
        "angin sedang": 6.8,
        "angin segar": 9.4,
        "angin kuat": 12.4,
        "angin kencang": 15.5,
        "angin sangat kencang": 19.0,
        "badai": 22.6,
        "badai kuat": 26.5,
        "badai sangat kuat": 30.6,
        "topan": 33.0
    }

    return mapping.get(kategori, np.nan)

def buat_grafik_monitoring(data):
    data_grafik = data.sort_values("datetime").copy()

    status_unik = (
        data_grafik["status"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    jumlah_wind_asli = data_grafik["windspeed_clean"].notna().sum()

    # Kalau masih ada windspeed asli, pakai windspeed asli saja.
    # Ini supaya status Aman tidak kemasukan angka estimasi 15.5.
    if jumlah_wind_asli > 0:
        data_plot = data_grafik.dropna(subset=["windspeed_clean"]).copy()
        y_col = "windspeed_clean"

    # Kalau seluruh windspeed kosong DAN statusnya memang Bahaya,
    # baru pakai estimasi dari kategori Beaufort.
    elif len(status_unik) == 1 and status_unik[0] == "Bahaya":
        data_grafik["windspeed_plot"] = data_grafik["kategori_beaufort"].apply(
            estimasi_wind_dari_beaufort
        )

        data_plot = data_grafik.dropna(subset=["windspeed_plot"]).copy()
        y_col = "windspeed_plot"

    # Kalau bukan Bahaya dan windspeed kosong, jangan dipaksa estimasi.
    else:
        st.warning("Data kecepatan angin asli belum tersedia untuk status yang dipilih.")
        return

    if data_plot.empty:
        st.warning("Data kecepatan angin belum tersedia untuk ditampilkan pada grafik.")
        return

    fig = px.line(
        data_plot,
        x="datetime",
        y=y_col,
        markers=True,
        title="Kecepatan Angin Berdasarkan Waktu"
    )

    fig.update_layout(
        template="plotly_dark",
        height=430,
        yaxis_title="Wind Speed (m/s)",
        xaxis_title="Waktu"
    )

    st.plotly_chart(fig, use_container_width=True)

jam_opsi = [time(i, 0) for i in range(24)]

# =========================
# HALAMAN MASYARAKAT
# =========================
if st.session_state.page == "Masyarakat":

    if st.session_state.public_df is not None:
        masyarakat_df = st.session_state.public_df.copy()
    else:
        masyarakat_df = df.copy()

    if st.session_state.admin_login:
        st.markdown("""
        <div class="admin-note">
            Anda sedang melihat tampilan masyarakat sebagai admin.
        </div>
        """, unsafe_allow_html=True)

        kembali_col1, kembali_col2 = st.columns([8, 2])
        with kembali_col2:
            if st.button("Kembali ke Dashboard Admin", use_container_width=True):
                st.session_state.page = "Admin"
                st.rerun()

    if st.session_state.public_df is not None:
        st.info(f"Data masyarakat saat ini menggunakan hasil publikasi admin: {st.session_state.public_info}")

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.markdown("## Cek Potensi Angin Kencang")
    st.markdown(
        "<p class='small-note'>Pilih rentang tanggal dan jam untuk melihat informasi potensi angin kencang berdasarkan data historis AWS Digi Surabaya.</p>",
        unsafe_allow_html=True
    )

    tanggal_opsi_masyarakat = tanggal_tersedia(masyarakat_df)

    if len(tanggal_opsi_masyarakat) == 0:
        st.error("Tidak ada tanggal valid pada data.")
        st.stop()

    tanggal_awal_kalender, tanggal_akhir_kalender = batas_kalender(masyarakat_df, tambah_tahun=5)

    c1, c2, c3, c4 = st.columns(4)

    key_suffix_masyarakat = str(st.session_state.public_info).replace(" ", "_").replace(".", "_")

    with c1:
        start_date = st.date_input(
            "Tanggal mulai",
            value=min(tanggal_opsi_masyarakat),
            min_value=tanggal_awal_kalender,
            max_value=tanggal_akhir_kalender,
            format="YYYY-MM-DD",
            key=f"masyarakat_start_{key_suffix_masyarakat}"
        )

    with c2:
        end_date = st.date_input(
            "Tanggal akhir",
            value=max(tanggal_opsi_masyarakat),
            min_value=tanggal_awal_kalender,
            max_value=tanggal_akhir_kalender,
            format="YYYY-MM-DD",
            key=f"masyarakat_end_{key_suffix_masyarakat}"
        )

    with c3:
        start_time = st.selectbox(
            "Jam mulai",
            jam_opsi,
            format_func=lambda x: x.strftime("%H:%M"),
            key=f"masyarakat_jam_mulai_{key_suffix_masyarakat}"
        )

    with c4:
        end_time = st.selectbox(
            "Jam akhir",
            jam_opsi,
            index=23,
            format_func=lambda x: x.strftime("%H:%M"),
            key=f"masyarakat_jam_akhir_{key_suffix_masyarakat}"
        )

    validasi_tanggal_dipilih(
        start_date,
        end_date,
        tanggal_opsi_masyarakat,
        sumber_data="data masyarakat"
    )

    if start_time > end_time:
        st.error("Jam mulai tidak boleh lebih besar dari jam akhir.")
        st.stop()

    data = filter_data(masyarakat_df, start_date, end_date, start_time, end_time)

    if data.empty:
        st.warning("Tidak ada data pada rentang tanggal dan jam yang dipilih.")
        st.stop()

    latest = data.iloc[-1]

    avg_prob = data["prob_gust_percent"].mean()
    max_prob = data["prob_gust_percent"].max()
    avg_wind = data["windspeed_clean"].mean()
    max_wind = data["windspeed_clean"].max()
    dominant_status = nilai_aman(data["status"])

    latest_status = ambil_nilai(latest, "status")
    latest_kategori = ambil_nilai(latest, "kategori_beaufort")

    status_class, status_title, status_desc = get_status_style(latest_status)

    st.markdown(f"""
    <div class="status-card {status_class}">
        <div class="status-title">{status_title}</div>
        <div class="status-desc">
            Status pada periode <b>{start_date}</b> sampai <b>{end_date}</b>,
            pukul <b>{start_time.strftime('%H:%M')}</b>–<b>{end_time.strftime('%H:%M')}</b>
            adalah <b>{latest_status}</b>. {status_desc}
        </div>
    </div>
    """, unsafe_allow_html=True)

    kecepatan_tampil = max_wind

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Kecepatan Angin Maksimum", format_angka(kecepatan_tampil, " m/s"))
    m2.metric("Probabilitas", format_angka(latest["prob_gust_percent"], "%"))
    m3.metric("Status", latest_status)
    m4.metric("Kategori", latest_kategori)

    st.markdown("## Ringkasan")

    list_rekom = "".join([f"<li>{rec}</li>" for rec in rekomendasi(latest_status)])

    ringkasan_html = (
        '<div class="summary-box">'
        '<p><b>Ringkasan periode:</b></p>'
        '<ul>'
        f'<li>Rata-rata kecepatan angin: <b>{format_angka(avg_wind, " m/s")}</b></li>'
        f'<li>Kecepatan angin maksimum: <b>{format_angka(max_wind, " m/s")}</b></li>'
        f'<li>Rata-rata probabilitas: <b>{format_angka(avg_prob, "%")}</b></li>'
        f'<li>Maksimum probabilitas: <b>{format_angka(max_prob, "%")}</b></li>'
        f'<li>Status dominan: <b>{dominant_status}</b></li>'
        '</ul>'
        '<p><b>Kesimpulan:</b><br>'
        'Berdasarkan hasil model Regresi Logistik, kondisi pada periode yang dipilih '
        f'termasuk dalam kategori <b>{latest_status}</b>.</p>'
        '<p><b>Rekomendasi:</b></p>'
        f'<ol>{list_rekom}</ol>'
        '</div>'
    )

    st.markdown(ringkasan_html, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# =========================
# HALAMAN ADMIN
# =========================
else:

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.markdown("## Dashboard Admin")
    st.markdown(
        "<p class='small-note'>Halaman ini digunakan untuk upload CSV, memantau data historis, distribusi risiko, grafik monitoring, serta parameter model Regresi Logistik.</p>",
        unsafe_allow_html=True
    )

    # =========================
    # LOGIN ADMIN
    # =========================
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    if not st.session_state.admin_login:
        st.markdown("### Login Admin")

        username = st.text_input("Masukkan Username Admin")
        password = st.text_input("Masukkan Password Admin", type="password")

        login_col1, login_col2 = st.columns([1, 1])

        with login_col1:
            if st.button("Login Admin", use_container_width=True):
                if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                    st.session_state.admin_login = True
                    st.success("Login admin berhasil.")
                    st.rerun()
                else:
                    st.error("Username atau password salah.")

        with login_col2:
            if st.button("Kembali ke Halaman Masyarakat", use_container_width=True):
                st.session_state.page = "Masyarakat"
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
        st.stop()

    st.success("Login admin berhasil.")

    admin_col1, admin_col2, admin_col3 = st.columns([6, 2, 1])

    with admin_col2:
        if st.button("Lihat Mode Masyarakat", use_container_width=True):
            st.session_state.page = "Masyarakat"
            st.rerun()

    with admin_col3:
        if st.button("Logout", use_container_width=True):
            st.session_state.admin_login = False
            st.session_state.page = "Masyarakat"
            st.rerun()

    # =========================
    # UPLOAD CSV ADMIN
    # =========================
    st.markdown("### Upload Data CSV")

    uploaded_csv = st.file_uploader(
        "Upload CSV data AWS untuk dianalisis",
        type=["csv"]
    )

    if uploaded_csv is None:
        st.info("Silakan upload file CSV terlebih dahulu untuk menampilkan hasil analisis.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.stop()

    admin_df, hasil_prediksi_model = proses_csv_admin(uploaded_csv)

    st.success("CSV berhasil di-upload dan siap dianalisis.")

    if hasil_prediksi_model:
        st.info(
            "CSV tidak memiliki kolom probabilitas/status, sehingga sistem menghitung probabilitas "
            "menggunakan parameter model Regresi Logistik."
        )

    publish_col1, publish_col2 = st.columns([3, 1])

    with publish_col2:
        if st.button("Publikasikan ke Halaman Masyarakat", use_container_width=True):
            st.session_state.public_df = admin_df.copy()
            st.session_state.public_info = uploaded_csv.name
            st.success("Data hasil analisis berhasil dipublikasikan ke halaman masyarakat.")

    tanggal_opsi_admin = tanggal_tersedia(admin_df)

    if len(tanggal_opsi_admin) == 0:
        st.error("Tidak ada tanggal valid pada CSV yang di-upload.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.stop()

    tanggal_awal_admin, tanggal_akhir_admin = batas_kalender(admin_df, tambah_tahun=5)

    f1, f2, f3, f4, f5 = st.columns(5)

    key_suffix_admin = f"{uploaded_csv.name}_{len(admin_df)}".replace(" ", "_").replace(".", "_")

    with f1:
        start_date = st.date_input(
            "Tanggal mulai",
            value=min(tanggal_opsi_admin),
            min_value=tanggal_awal_admin,
            max_value=tanggal_akhir_admin,
            format="YYYY-MM-DD",
            key=f"admin_start_{key_suffix_admin}"
        )

    with f2:
        end_date = st.date_input(
            "Tanggal akhir",
            value=max(tanggal_opsi_admin),
            min_value=tanggal_awal_admin,
            max_value=tanggal_akhir_admin,
            format="YYYY-MM-DD",
            key=f"admin_end_{key_suffix_admin}"
        )

    with f3:
        start_time = st.selectbox(
            "Jam mulai",
            jam_opsi,
            format_func=lambda x: x.strftime("%H:%M"),
            key=f"admin_jam_mulai_{key_suffix_admin}"
        )

    with f4:
        end_time = st.selectbox(
            "Jam akhir",
            jam_opsi,
            index=23,
            format_func=lambda x: x.strftime("%H:%M"),
            key=f"admin_jam_akhir_{key_suffix_admin}"
        )

    with f5:
        status_opsi = ["Semua"] + sorted(admin_df["status"].dropna().unique().tolist())
        pilih_status = st.selectbox("Status", status_opsi, key=f"admin_status_{key_suffix_admin}")

    validasi_tanggal_dipilih(
        start_date,
        end_date,
        tanggal_opsi_admin,
        sumber_data="CSV yang di-upload"
    )

    if start_time > end_time:
        st.error("Jam mulai tidak boleh lebih besar dari jam akhir.")
        st.stop()

    data = filter_data(admin_df, start_date, end_date, start_time, end_time)

    if pilih_status != "Semua":
        data = data[data["status"] == pilih_status]

    if data.empty:
        st.warning("Tidak ada data sesuai filter.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.stop()

    latest = data.iloc[-1]
    latest_status = ambil_nilai(latest, "status")

    st.markdown("### Ringkasan Monitoring")

    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Rata-rata Wind Speed", format_angka(data["windspeed_clean"].mean(), " m/s"))
    a2.metric("Maks Wind Speed", format_angka(data["windspeed_clean"].max(), " m/s"))
    a3.metric("Rata-rata Probabilitas", format_angka(data["prob_gust_percent"].mean(), "%"))
    a4.metric("Status Terbaru", latest_status)

    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Grafik Monitoring",
        "📋 Data Historis",
        "📊 Distribusi Risiko",
        "🧠 Detail Model"
    ])

    with tab1:
        buat_grafik_monitoring(data)

    with tab2:
        tampil_data = data.drop(columns=["jam"], errors="ignore")
        tampil_data = tampil_data.drop(columns=["windspeed_mean"], errors="ignore")
        tampil_data = tampil_data.rename(columns={"windspeed_clean": "windspeed_mean"})

        st.dataframe(tampil_data, use_container_width=True, hide_index=True)

        csv = tampil_data.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Data CSV",
            data=csv,
            file_name="data_angin_kencang_admin.csv",
            mime="text/csv"
        )

    with tab3:
        d1, d2 = st.columns(2)

        with d1:
            status_count = data["status"].value_counts().reset_index()
            status_count.columns = ["status", "jumlah"]

            fig3 = px.pie(
                status_count,
                names="status",
                values="jumlah",
                title="Distribusi Status Risiko"
            )
            fig3.update_layout(template="plotly_dark", height=420)
            st.plotly_chart(fig3, use_container_width=True)

        with d2:
            beaufort_count = data["kategori_beaufort"].value_counts().reset_index()
            beaufort_count.columns = ["kategori_beaufort", "jumlah"]

            fig4 = px.bar(
                beaufort_count,
                x="kategori_beaufort",
                y="jumlah",
                title="Distribusi Kategori"
            )
            fig4.update_layout(template="plotly_dark", height=420)
            st.plotly_chart(fig4, use_container_width=True)

    with tab4:
        st.markdown("### Informasi Model")
        st.write("Model yang digunakan: **Regresi Logistik**")
        st.write("Model ini digunakan untuk mengklasifikasikan potensi kejadian angin kencang berdasarkan parameter cuaca.")

        st.markdown("**Fitur model:**")
        st.json(model_params["fitur"])

        st.markdown("**Intercept:**")
        st.code(model_params["intercept"])

        st.markdown("**Koefisien:**")
        st.json(model_params["coef"])

        st.markdown("**Ambang probabilitas:**")
        st.code(model_params["ambang_probabilitas"])

        st.latex(r"P = \frac{1}{1 + e^{-z}}")

    st.markdown('</div>', unsafe_allow_html=True)