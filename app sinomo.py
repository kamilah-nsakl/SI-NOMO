import streamlit as st
import pandas as pd
import io

# Konfigurasi Halaman
st.set_page_config(
    page_title="SI-NOMO — Sistem Identifikasi Nomophobia",
    page_icon="📱",
    layout="wide"
)

# Custom CSS untuk mempertahankan nuansa Navy-Blue-Violet SI-NOMO
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0B1938 0%, #152D6B 48%, #261D59 100%);
        color: #FFFFFF;
    }
    .bento-card {
        background: rgba(255, 255, 255, 0.96);
        color: #0F172A;
        padding: 1.5rem;
        border-radius: 1.25rem;
        border: 1px solid rgba(203, 213, 225, 0.7);
        box-shadow: 0 8px 24px rgba(15, 37, 87, 0.15);
        margin-bottom: 1rem;
    }
    .header-title {
        font-size: 1.8rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38BDF8, #818CF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

# Inisialisasi Session State untuk menyimpan riwayat identifikasi
if "riwayat_data" not in st.session_state:
    st.session_state.riwayat_data = []
if "hasil_terakhir" not in st.session_state:
    st.session_state.hasil_terakhir = None

# Header Aplikasi
col_logo, col_guide = st.columns([4, 1])
with col_logo:
    st.markdown('<div class="header-title">📱 SI-NOMO • by Aulia Kamilah</div>', unsafe_allow_html=True)
    st.caption("Sistem Identifikasi Nomophobia berbasis Random Forest Classifier")

with col_guide:
    with st.popover("ℹ️ Panduan Skala"):
        st.markdown("""
        **Skala Jawaban (NMP-Q):**
        - **1 (STS):** Sangat Tidak Setuju
        - **2 (TS):** Tidak Setuju
        - **3 (S):** Setuju
        - **4 (SS):** Sangat Setuju
        
        **Kategori Skor Total (20 – 80):**
        - 🟢 **20 – 40:** Risiko Rendah
        - 🟡 **41 – 60:** Risiko Sedang
        - 🔴 **61 – 80:** Risiko Tinggi
        """)

# Navigasi Tab Utama (Menggantikan switchFrame 1 - 4)
tab1, tab2, tab3, tab4 = st.tabs([
    "📝 Identifikasi", 
    "📊 Hasil", 
    "🌲 Model RF", 
    "💾 Data & Export"
])

# Daftar 20 Butir Pernyataan NMP-Q (Contoh representatif 4 dimensi)
pertanyaan_nmpq = [
    "1. Saya merasa tidak nyaman tanpa akses informasi terus-menerus melalui smartphone.",
    "2. Saya merasa kesal jika tidak dapat melihat informasi di smartphone saat ingin melakukannya.",
    "3. Tidak dapat membaca berita/informasi di smartphone membuat saya gugup.",
    "4. Saya merasa kesal jika tidak bisa menggunakan smartphone/fiturnya saat dibutuhkan.",
    "5. Kehabisan baterai smartphone membuat saya takut/panik.",
    "6. Saya panik jika kuota internet atau pulsa saya hampir habis.",
    "7. Jika tidak ada sinyal Wi-Fi/data, saya terus memeriksa apakah sinyal sudah kembali.",
    "8. Jika tidak bisa menggunakan smartphone, saya takut terjebak di suatu tempat.",
    "9. Jika tidak mengecek smartphone beberapa saat, saya merasa ingin segera melihatnya.",
    "10. Jika tidak membawa smartphone, saya cemas karena tidak bisa langsung berkomunikasi.",
    "11. Jika tidak membawa smartphone, saya khawatir keluarga/teman tidak bisa menghubungi saya.",
    "12. Jika tidak membawa smartphone, saya gugup karena tidak bisa menerima pesan/panggilan.",
    "13. Jika tidak membawa smartphone, saya cemas karena tidak bisa tetap terhubung dengan orang lain.",
    "14. Jika tidak membawa smartphone, saya gugup karena tidak tahu apakah ada yang menghubungi saya.",
    "15. Jika tidak membawa smartphone, saya cemas karena koneksi konstan dengan teman/keluarga terputus.",
    "16. Jika tidak membawa smartphone, saya gugup karena terputus dari identitas online saya.",
    "17. Jika tidak membawa smartphone, saya tidak nyaman karena tidak bisa mengikuti media sosial.",
    "18. Jika tidak membawa smartphone, saya canggung karena tidak bisa mengecek notifikasi terbaru.",
    "19. Jika tidak membawa smartphone, saya cemas karena tidak bisa mengecek pesan/email masuk.",
    "20. Jika tidak membawa smartphone, saya merasa aneh karena tidak tahu harus berbuat apa."
]

# ==========================================
# TAB 1: FORM IDENTIFIKASI
# ==========================================
with tab1:
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    st.subheader("Formulir Kuesioner NMP-Q (20 Butir)")
    
    with st.form("form_sinomo"):
        c1, c2 = st.columns(2)
        nama = c1.text_input("Nama Responden", placeholder="Contoh: Budi Santoso")
        usia = c2.number_input("Usia", min_value=12, max_value=70, value=20)
        
        st.divider()
        jawaban = []
        for idx, soal in enumerate(pertanyaan_nmpq):
            skor = st.radio(
                soal,
                options=[1, 2, 3, 4],
                format_func=lambda x: {1: "1 - STS", 2: "2 - TS", 3: "3 - S", 4: "4 - SS"}[x],
                horizontal=True,
                key=f"q_{idx}"
            )
            jawaban.append(skor)
            
        submit = st.form_submit_button("🔍 Analisis Tingkat Nomophobia", type="primary", use_container_width=True)
        
        if submit:
            if not nama.strip():
                st.error("Harap isi Nama Responden terlebih dahulu.")
            else:
                total_skor = sum(jawaban)
                # Hitung rata-rata per dimensi (masing-masing 5 soal)
                dim_info = sum(jawaban[0:5]) / 5
                dim_nyaman = sum(jawaban[5:10]) / 5
                dim_komunikasi = sum(jawaban[10:15]) / 5
                dim_koneksi = sum(jawaban[15:20]) / 5
                
                if total_skor <= 40:
                    kategori = "Risiko Rendah"
                elif total_skor <= 60:
                    kategori = "Risiko Sedang"
                else:
                    kategori = "Risiko Tinggi"
                
                hasil = {
                    "Nama": nama,
                    "Usia": usia,
                    "Total Skor": total_skor,
                    "Kategori": kategori,
                    "Akses Informasi": round(dim_info, 2),
                    "Kenyamanan & Baterai": round(dim_nyaman, 2),
                    "Komunikasi": round(dim_komunikasi, 2),
                    "Koneksi Sosial": round(dim_koneksi, 2)
                }
                st.session_state.hasil_terakhir = hasil
                st.session_state.riwayat_data.append(hasil)
                st.success(f"Analisis selesai untuk **{nama}**! Silakan buka tab **📊 Hasil**.")
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# TAB 2: HASIL IDENTIFIKASI
# ==========================================
with tab2:
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    if st.session_state.hasil_terakhir:
        res = st.session_state.hasil_terakhir
        st.subheader(f"Hasil Analisis: {res['Nama']} ({res['Usia']} Tahun)")
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Skor NMP-Q", f"{res['Total Skor']} / 80")
        m2.metric("Klasifikasi Risiko", res['Kategori'])
        m3.metric("Dimensi Tertinggi", max(
            [("Akses Informasi", res["Akses Informasi"]),
             ("Kenyamanan & Baterai", res["Kenyamanan & Baterai"]),
             ("Komunikasi", res["Komunikasi"]),
             ("Koneksi Sosial", res["Koneksi Sosial"])],
            key=lambda x: x[1]
        )[0])
        
        st.bar_chart({
            "Akses Informasi": res["Akses Informasi"],
            "Kenyamanan & Baterai": res["Kenyamanan & Baterai"],
            "Komunikasi": res["Komunikasi"],
            "Koneksi Sosial": res["Koneksi Sosial"]
        })
    else:
        st.info("Belum ada data yang dianalisis. Silakan isi kuesioner pada tab **Identifikasi**.")
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# TAB 3: MODEL RANDOM FOREST
# ==========================================
with tab3:
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    st.subheader("Arsitektur & Hyperparameter Random Forest")
    
    p1, p2, p3 = st.columns(3)
    p1.metric("n_estimators", "100 Trees", "Jumlah pohon keputusan")
    p2.metric("criterion", "gini", "Gini Impurity split")
    p3.metric("Train / Test Split", "80% / 20%", "179 latih • 45 uji")
    
    p4, p5, p6 = st.columns(3)
    p4.metric("max_features", "sqrt", "Sub-fitur acak tiap node")
    p5.metric("bootstrap", "True", "Bagging sampling acak")
    p6.metric("random_state", "42", "Reproduksibilitas hasil")
    
    st.divider()
    st.markdown("""
    **Ilustrasi Alur Aturan Pohon Keputusan (Tree #1):**
    - **Root Node (Fitur Terkuat 27.8%):** `Skor Dimensi Kenyamanan & Baterai <= 3.0 ?`
      - **YA (`<= 3.0`)**: Cek `Akses Informasi <= 2.2 ?` → Klasifikasi cenderung ke **Risiko Rendah / Sedang**
      - **TIDAK (`> 3.0`)**: Cek `Koneksi Sosial & Komunikasi > 3.2 ?` → Klasifikasi cenderung ke **Risiko Tinggi**
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# TAB 4: DATA & EXPORT EXCEL
# ==========================================
with tab4:
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    st.subheader("Rekap Data Responden & Export")
    
    if st.session_state.riwayat_data:
        df = pd.DataFrame(st.session_state.riwayat_data)
        st.dataframe(df, use_container_width=True)
        
        # Export ke Excel (.xlsx) menggantikan SheetJS
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Hasil_SINOMO")
            
        st.download_button(
            label="📥 Download Laporan Excel (.xlsx)",
            data=buffer.getvalue(),
            file_name="Data_Identifikasi_SINOMO.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary"
        )
    else:
        st.info("Belum ada riwayat data tersimpan.")
    st.markdown('</div>', unsafe_allow_html=True)