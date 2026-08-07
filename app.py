import datetime
from io import BytesIO
import urllib.parse
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from PIL import Image
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN & TEMA VISUAL (CSS)
# ==========================================
st.set_page_config(
    page_title="Sistem Laporan Harian - PT BMB",
    page_icon="👷‍♂️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Kustomisasi CSS untuk tampilan modern, profesional, dan responsif
st.markdown(
    """
    <style>
    /* Import Font Utama */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Variable Warna Brand BMB */
    :root {
        --bmb-orange: #FF7A00;
        --bmb-dark: #23211E;
        --bmb-light-bg: #FFF9F2;
    }

    /* Container Utama */
    .main .block-container {
        max-width: 800px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* Header Banner */
    .header-card {
        background: linear-gradient(135deg, #FF7A00 0%, #D95F00 100%);
        padding: 24px 20px;
        border-radius: 16px;
        color: white;
        text-align: center;
        box-shadow: 0 10px 20px rgba(255, 122, 0, 0.2);
        margin-bottom: 24px;
    }
    .header-card h1 {
        color: white !important;
        font-size: 22px !important;
        font-weight: 800 !important;
        margin: 0 !important;
        letter-spacing: 0.5px;
    }
    .header-card p {
        font-size: 13px;
        margin-top: 6px;
        opacity: 0.95;
        font-style: italic;
    }

    /* Tab Menu Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E8E1D6;
        padding: 6px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
        color: #23211E;
        background-color: transparent;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FF7A00 !important;
        color: white !important;
    }

    /* Container Form / Card */
    div[data-testid="stForm"] {
        background-color: #FFFFFF;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #F2E6D6;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
    }

    /* Pratinjau Teks WhatsApp */
    .wa-preview-box {
        background-color: #EFEAE2;
        border-left: 4px solid #25D366;
        padding: 16px;
        border-radius: 12px;
        font-family: monospace;
        font-size: 13px;
        white-space: pre-wrap;
        color: #111B21;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.08);
        margin-bottom: 12px;
    }

    /* Custom Total Box */
    .total-badge {
        background: #FFF1E3;
        border: 1.5px solid #FFE3C4;
        color: #B34C00;
        padding: 12px;
        border-radius: 10px;
        text-align: right;
        font-weight: 700;
        font-size: 16px;
    }

    /* Responsive adjustment */
    @media (max-width: 640px) {
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .header-card h1 {
            font-size: 18px !important;
        }
    }
    </style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. HELPER FUNCTIONS & KONEKSI API
# ==========================================
@st.cache_resource
def get_gspread_client():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "credentials.json", scope
    )
    return gspread.authorize(creds)


def save_to_sheet(sheet_name, data_row):
    try:
        client = get_gspread_client()
        # Ganti dengan nama Google Sheets Anda
        sheet = client.open("Laporan_Harian_BMB").worksheet(sheet_name)
        sheet.append_row(data_row)
        return True
    except Exception as e:
        st.error(f"❌ Gagal menyimpan data ke Google Sheets: {e}")
        return False


def format_tanggal_indo(date_obj):
    if not date_obj:
        return "-"
    hari = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
    bulan = [
        "",
        "Januari",
        "Februari",
        "Maret",
        "April",
        "Mei",
        "Juni",
        "Juli",
        "Agustus",
        "September",
        "Oktober",
        "November",
        "Desember",
    ]
    idx_hari = int(date_obj.strftime("%w"))
    idx_bulan = int(date_obj.strftime("%m"))
    return f"{hari[idx_hari]}, {date_obj.day} {bulan[idx_bulan]} {date_obj.year}"


def render_wa_share_button(wa_text):
    encoded_wa = urllib.parse.quote(wa_text)
    wa_url = f"https://wa.me/?text={encoded_wa}"

    st.markdown("### 📋 Ringkasan & Kirim Laporan")
    st.markdown(
        f'<div class="wa-preview-box">{wa_text}</div>', unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown(
            f"""
            <a href="{wa_url}" target="_blank" style="text-decoration:none;">
                <button style="width:100%; background: linear-gradient(135deg, #2FE072, #25D366); color:white; border:none; padding:12px; border-radius:10px; font-weight:bold; cursor:pointer; font-size:14px; box-shadow: 0 4px 12px rgba(37,211,102,0.3);">
                    📲 Share Ke WhatsApp
                </button>
            </a>
            """,
            unsafe_allow_html=True,
        )


# ==========================================
# 3. HEADER BMB
# ==========================================
st.markdown(
    """
    <div class="header-card">
        <h1>🏢 PT BELIK MADU BERKAH</h1>
        <p>"Safety First YES, Accident No, BMB Berkah"</p>
    </div>
""",
    unsafe_allow_html=True,
)

# ==========================================
# 4. MODUL NAVIGATION (TABS)
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Progres",
    "🏗️ Scaffolding",
    "⚠️ TBM Lapangan",
    "🏢 TBM Kantor",
])

# ------------------------------------------
# TAB 1: PROGRES PEKERJAAN
# ------------------------------------------
with tab1:
    st.subheader("📋 Laporan Progres Pekerjaan")

    with st.form("form_progres", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            tanggal = st.date_input(
                "Tanggal", datetime.date.today(), key="p_tgl"
            )
        with col2:
            status = st.selectbox(
                "Status Pekerjaan",
                ["Sedang Berjalan", "Pending", "Finish"],
                key="p_stat",
            )

        nama_pekerjaan = st.text_input(
            "Nama Pekerjaan",
            placeholder="Contoh: Maintenance Piping",
            key="p_nama",
        ).upper()

        ket_pending = ""
        if status == "Pending":
            ket_pending = st.text_area(
                "Keterangan Pending *",
                placeholder="Alasan pekerjaan ditunda...",
                key="p_pend",
            )

        col3, col4 = st.columns(2)
        with col3:
            lokasi = st.text_input(
                "Lokasi Pekerjaan",
                placeholder="Contoh: CWP PLTU Pacitan",
                key="p_lok",
            )
            durasi = st.text_input(
                "Durasi Pekerjaan", placeholder="Contoh: 10 Hari", key="p_dur"
            )
        with col4:
            hari_ke = st.number_input(
                "Hari Ke-", min_value=1, step=1, key="p_hk"
            )
            manpower = st.number_input(
                "Jumlah Manpower", min_value=0, step=1, key="p_mp"
            )

        progres = st.text_area(
            "Progres Pekerjaan Hari Ini *",
            placeholder="1. Pembongkaran Tangga\n2. Pencopotan Baut",
            key="p_prog",
        )
        prosentase = st.slider(
            "Prosentase Seluruh Progres (%)", 0, 100, 0, key="p_prs"
        )

        col5, col6 = st.columns(2)
        with col5:
            rencana_besok = st.text_area(
                "Rencana Besok",
                placeholder="Pekerjaan esok hari...",
                key="p_rcn",
            )
        with col6:
            kendala = st.text_area(
                "Kendala Lapangan",
                placeholder="Kendala yang dihadapi...",
                key="p_knd",
            )

        uploaded_files = st.file_uploader(
            "Upload Foto (Dapat pilih beberapa)",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="p_img",
        )

        btn_submit = st.form_submit_button(
            "💾 Simpan & Buat Laporan", use_container_width=True
        )

    if btn_submit:
        if not nama_pekerjaan or not progres.strip():
            st.error("⚠️ Nama Pekerjaan dan Progres Hari Ini Wajib Diisi!")
        elif status == "Pending" and not ket_pending.strip():
            st.error("⚠️ Keterangan Pending Wajib Diisi!")
        else:
            status_str = f"📌 Status Pekerjaan: {status}" + (
                f" ({ket_pending})" if status == "Pending" else ""
            )
            foto_line = (
                f"📷 Foto: {len(uploaded_files)} foto terlampir\n\n"
                if uploaded_files
                else ""
            )

            wa_text = (
                "📋 *LAPORAN HARIAN PROGRES PEKERJAAN*\n"
                "🏢 *PT BELIK MADU BERKAH*\n\n"
                f"📅 Tanggal: {format_tanggal_indo(tanggal)}\n"
                f"🔧 Nama Pekerjaan: {nama_pekerjaan}\n"
                f"{status_str}\n"
                f"📍 Lokasi Pekerjaan: {lokasi}\n"
                f"⏱️ Durasi Pekerjaan: {durasi}\n"
                f"📆 Hari Ke: {hari_ke}\n"
                f"👥 Jumlah Manpower: {manpower if manpower else '-'}\n\n"
                f"✅ Progres Pekerjaan Hari Ini:\n{progres}\n\n"
                f"📊 Prosentase Seluruh Progres: {prosentase}%\n\n"
                f"🔜 Rencana Pekerjaan Besok:\n{rencana_besok if rencana_besok else '-'}\n\n"
                f"⚠️ Kendala: {kendala if kendala else '-'}\n\n"
                f"{foto_line}"
                "✅ Safety First YES, Accident No, BMB Berkah"
            )

            row_data = [
                str(tanggal),
                nama_pekerjaan,
                status,
                ket_pending,
                lokasi,
                durasi,
                hari_ke,
                manpower,
                progres,
                prosentase,
                rencana_besok,
                kendala,
            ]
            if save_to_sheet("Progres_Pekerjaan", row_data):
                st.success("✅ Laporan Berhasil Disimpan!")
                render_wa_share_button(wa_text)

# ------------------------------------------
# TAB 2: SCAFFOLDING
# ------------------------------------------
with tab2:
    st.subheader("🏗️ Laporan Pemasangan / Pembongkaran Scaffolding")

    with st.form("form_scaffolding"):
        col1, col2 = st.columns(2)
        with col1:
            jenis_kegiatan = st.selectbox(
                "Jenis Kegiatan", ["PEMASANGAN", "PEMBONGKARAN"], key="sc_jn"
            )
        with col2:
            tanggal = st.date_input(
                "Tanggal", datetime.date.today(), key="sc_tgl"
            )

        lokasi = st.text_input(
            "Lokasi", placeholder="Contoh: CWP PLTU Pacitan", key="sc_lok"
        )

        col3, col4 = st.columns(2)
        with col3:
            jenis_po = st.radio(
                "Jenis PO", ["Kontrak Payung", "Over Haul"], key="sc_po"
            )
        with col4:
            area = ""
            if jenis_po == "Over Haul":
                area = st.radio(
                    "Area Over Haul",
                    ["Turbin", "Common", "Boiler"],
                    key="sc_ar",
                )

        p, l, t, tp, tl, total, user_req, ket_bongkar = (
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            "",
            "",
        )

        if jenis_kegiatan == "PEMASANGAN":
            st.markdown("#### Ukuran Scaffolding (m)")
            c1, c2, c3 = st.columns(3)
            with c1:
                p = st.number_input("Panjang (m)", min_value=0.0, key="sc_p")
            with c2:
                l = st.number_input("Lebar (m)", min_value=0.0, key="sc_l")
            with c3:
                t = st.number_input("Tinggi (m)", min_value=0.0, key="sc_t")

            st.markdown("#### Tangga (m)")
            c4, c5 = st.columns(2)
            with c4:
                tp = st.number_input(
                    "Tangga Panjang (m)", min_value=0.0, key="sc_tp"
                )
            with c5:
                tl = st.number_input(
                    "Tangga Lebar (m)", min_value=0.0, key="sc_tl"
                )

            # Hitung Otomatis Volume
            total = round((p * l * t) + (tp * tl), 2)
            st.markdown(
                f'<div class="total-badge">Total Volume + Luas Tangga: <b>{total} m³</b></div><br>',
                unsafe_allow_html=True,
            )

            user_req = st.text_input("Nama User Request", key="sc_usr").upper()
        else:
            ket_bongkar = st.text_area(
                "Keterangan Pembongkaran", key="sc_kbr"
            )

        uploaded_file = st.file_uploader(
            "Upload Foto (Wajib 1 Foto)",
            type=["jpg", "png", "jpeg"],
            key="sc_img",
        )

        btn_scaff = st.form_submit_button(
            "💾 Simpan & Buat Laporan", use_container_width=True
        )

    if btn_scaff:
        if not lokasi.strip():
            st.error("⚠️ Lokasi wajib diisi!")
        elif not uploaded_file:
            st.error("⚠️ Foto Dokumentasi Wajib Diunggah!")
        else:
            po_str = f"{jenis_po}" + (f" ({area})" if area else "")

            if jenis_kegiatan == "PEMBONGKARAN":
                wa_text = (
                    "🏗️ *LAPORAN PEMBONGKARAN SCAFFOLDING*\n"
                    "🏢 *PT BELIK MADU BERKAH*\n\n"
                    f"📅 Tanggal: {format_tanggal_indo(tanggal)}\n"
                    f"📍 Lokasi: {lokasi}\n"
                    f"🧾 Jenis PO: {po_str}\n\n"
                    f"📝 Keterangan:\n{ket_bongkar if ket_bongkar else '-'}\n\n"
                    "📷 Foto: 1 foto terlampir\n\n"
                    "✅ Safety First YES, Accident No, BMB Berkah"
                )
            else:
                wa_text = (
                    "🏗️ *LAPORAN PEMASANGAN SCAFFOLDING*\n"
                    "🏢 *PT BELIK MADU BERKAH*\n\n"
                    f"📅 Tanggal: {format_tanggal_indo(tanggal)}\n"
                    f"📍 Lokasi: {lokasi}\n"
                    f"🧾 Jenis PO: {po_str}\n\n"
                    "📏 Ukuran Scaffolding (P x L x T):\n"
                    f"- Panjang: {p} m\n- Lebar: {l} m\n- Tinggi: {t} m\n"
                    "🪜 Tangga (P x L):\n"
                    f"- Panjang: {tp} m\n- Lebar: {tl} m\n"
                    f"🔢 Total (Volume Scaffolding + Luas Tangga): {total}\n\n"
                    f"👤 Nama User Request: {user_req if user_req else '-'}\n\n"
                    "📷 Foto: 1 foto terlampir\n\n"
                    "✅ Safety First YES, Accident No, BMB Berkah"
                )

            row_data = [
                jenis_kegiatan,
                str(tanggal),
                lokasi,
                jenis_po,
                area,
                p,
                l,
                t,
                tp,
                tl,
                total,
                user_req,
                ket_bongkar,
            ]
            if save_to_sheet("Scaffolding", row_data):
                st.success("✅ Laporan Scaffolding Disimpan!")
                render_wa_share_button(wa_text)

# ------------------------------------------
# TAB 3: TOOL BOX MEETING (TBM)
# ------------------------------------------
with tab3:
    st.subheader("⚠️ Tool Box Meeting (TBM) Lapangan")

    with st.form("form_tbm"):
        col1, col2 = st.columns(2)
        with col1:
            durasi_start = st.date_input(
                "Durasi Start", datetime.date.today(), key="t_ds"
            )
            hari_tanggal = st.date_input(
                "Hari / Tanggal TBM", datetime.date.today(), key="t_ht"
            )
            no_permit = st.text_input(
                "No Permit", placeholder="Contoh: PT-2026-001", key="t_np"
            )
            jam_kerja = st.text_input(
                "Jam Kerja", placeholder="08.00 - 17.00", key="t_jk"
            )
        with col2:
            durasi_finish = st.date_input(
                "Durasi Finish", datetime.date.today(), key="t_df"
            )
            tingkat_risiko = st.selectbox(
                "Tingkat Risiko",
                ["Low", "Moderat", "High", "Extreme"],
                key="t_tr",
            )
            no_po = st.text_input(
                "No PO", placeholder="Contoh: PO-99128", key="t_po"
            )
            man_power = st.number_input(
                "Man Power Hadir", min_value=0, step=1, key="t_mp"
            )

        nama_pekerjaan = st.text_input("Nama Pekerjaan *", key="t_nm").upper()
        progres_hari_ini = st.text_area("Progres Hari Ini", key="t_prg")

        col3, col4 = st.columns(2)
        with col3:
            risiko_bahaya = st.text_area("Risiko Bahaya", key="t_rb")
        with col4:
            pengendalian_risiko = st.text_area(
                "Pengendalian Risiko Bahaya", key="t_pr"
            )

        col5, col6 = st.columns(2)
        with col5:
            koordinator = st.text_input("Koordinator", key="t_ko").upper()
            pemateri = st.text_input("Pemateri TBM", key="t_pm").upper()
        with col6:
            safety = st.text_input("Safety Officer", key="t_sf").upper()
            tema = st.text_input("Tema TBM", key="t_tm")

        materi_tbm = st.text_area("Materi TBM", key="t_mat")

        st.info(
            "📋 **Kegiatan Rutin Included:** 1. Pemeriksaan kesehatan, 2. Ketaatan APD, 3. Pembagian tugas, 4. Sosialisasi bahaya/mitigasi, 5. Doa bersama."
        )

        uploaded_files = st.file_uploader(
            "Upload Foto TBM",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="t_img",
        )

        btn_tbm = st.form_submit_button(
            "💾 Simpan & Buat Laporan", use_container_width=True
        )

    if btn_tbm:
        if not nama_pekerjaan:
            st.error("⚠️ Nama Pekerjaan wajib diisi!")
        else:
            kegiatan_rutin = (
                "1. Pemeriksaan kondisi kesehatan pekerja\n"
                "2. Pemeriksaan terkait ketaatan pemakaian APD\n"
                "3. Pembagian dan sosialisasi tugas tiap personil\n"
                "4. Penyampaian bahaya dan resiko dan mitigasi\n"
                "5. Do'a sebelum melakukan pekerjaan"
            )
            foto_line = (
                f"📷 Foto: {len(uploaded_files)} foto terlampir\n\n"
                if uploaded_files
                else ""
            )

            wa_text = (
                "⚠️ *TOOL BOX MEETING (TBM)*\n"
                "🏢 *PT BELIK MADU BERKAH*\n\n"
                f"📅 Hari/Tanggal: {format_tanggal_indo(hari_tanggal)}\n"
                f"⏱️ Durasi Pekerjaan: {format_tanggal_indo(durasi_start)} s/d {format_tanggal_indo(durasi_finish)}\n"
                f"🚨 Tingkat Risiko: {tingkat_risiko}\n"
                f"📄 No Permit: {no_permit if no_permit else '-'}\n"
                f"🧾 No PO: {no_po if no_po else '-'}\n"
                f"🕐 Jam Kerja: {jam_kerja if jam_kerja else '-'}\n"
                f"🔧 Nama Pekerjaan: {nama_pekerjaan}\n\n"
                f"✅ Progres Hari Ini:\n{progres_hari_ini if progres_hari_ini else '-'}\n\n"
                f"⚠️ Risiko Bahaya:\n{risiko_bahaya if risiko_bahaya else '-'}\n\n"
                f"🛡️ Pengendalian Risiko Bahaya:\n{pengendalian_risiko if pengendalian_risiko else '-'}\n\n"
                f"👤 Koordinator: {koordinator if koordinator else '-'}\n"
                f"🦺 Safety: {safety if safety else '-'}\n"
                f"👥 Man Power Hadir: {man_power if man_power else '-'}\n\n"
                f"📚 Materi TBM: {materi_tbm if materi_tbm else '-'}\n"
                f"🎤 Pemateri: {pemateri if pemateri else '-'}\n"
                f"🏷️ Tema: {tema if tema else '-'}\n\n"
                f"📋 Kegiatan Rutin:\n{kegiatan_rutin}\n\n"
                f"{foto_line}"
                "✅ Safety First YES, Accident No, BMB Berkah"
            )

            row_data = [
                str(hari_tanggal),
                str(durasi_start),
                str(durasi_finish),
                tingkat_risiko,
                no_permit,
                no_po,
                jam_kerja,
                nama_pekerjaan,
                progres_hari_ini,
                risiko_bahaya,
                pengendalian_risiko,
                koordinator,
                safety,
                man_power,
                materi_tbm,
                pemateri,
                tema,
            ]
            if save_to_sheet("TBM_Lapangan", row_data):
                st.success("✅ Laporan TBM Disimpan!")
                render_wa_share_button(wa_text)

# ------------------------------------------
# TAB 4: TBM KANTOR
# ------------------------------------------
with tab4:
    st.subheader("🏢 Laporan TBM Kantor")

    with st.form("form_tbm_kantor"):
        col1, col2 = st.columns(2)
        with col1:
            tanggal = st.date_input(
                "Tanggal", datetime.date.today(), key="tk_tgl"
            )
            pemateri = st.text_input("Pemateri TBM *", key="tk_pm").upper()
        with col2:
            manpower = st.number_input(
                "Jumlah Man Power", min_value=0, step=1, key="tk_mp"
            )

        materi_tbm = st.text_area(
            "Materi TBM *",
            placeholder="Penyampaian arahan materi keselamatan kantor...",
            key="tk_mat",
        )

        uploaded_files = st.file_uploader(
            "Upload Foto TBM Kantor",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="tk_img",
        )

        btn_tbm_k = st.form_submit_button(
            "💾 Simpan & Buat Laporan", use_container_width=True
        )

    if btn_tbm_k:
        if not pemateri or not materi_tbm.strip():
            st.error("⚠️ Pemateri dan Materi TBM Wajib Diisi!")
        else:
            foto_line = (
                f"📷 Foto: {len(uploaded_files)} foto terlampir\n\n"
                if uploaded_files
                else ""
            )

            wa_text = (
                "🏢 *TBM KANTOR*\n"
                "🏢 *PT BELIK MADU BERKAH*\n\n"
                f"📅 Tanggal: {format_tanggal_indo(tanggal)}\n"
                f"🎤 Pemateri TBM: {pemateri}\n\n"
                f"📚 Materi TBM:\n{materi_tbm}\n\n"
                f"👥 Jumlah Man Power: {manpower if manpower else '-'}\n\n"
                f"{foto_line}"
                "✅ Safety First YES, Accident No, BMB Berkah"
            )

            row_data = [str(tanggal), pemateri, materi_tbm, manpower]
            if save_to_sheet("TBM_Kantor", row_data):
                st.success("✅ Laporan TBM Kantor Disimpan!")
                render_wa_share_button(wa_text)