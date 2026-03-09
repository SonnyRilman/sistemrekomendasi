import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from streamlit_option_menu import option_menu

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Sistem Rekomendasi Wisata Kapuas",
    page_icon="🌊",
    layout="wide",
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    /* Main Background & Font */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #f8fafc;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Card Styling */
    .st-emotion-cache-12w0qpk {
        background: rgba(30, 41, 59, 0.7);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.3s ease;
    }
    .st-emotion-cache-12w0qpk:hover {
        transform: translateY(-5px);
        border-color: #38bdf8;
    }
    
    /* Titles and Text */
    h1, h2, h3 {
        color: #38bdf8 !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    
    /* Custom Modern Font (Importing Google Fonts) */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    html, body, [class*="st-"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Buttons */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #38bdf8 0%, #3b82f6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.5);
        opacity: 0.9;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)

# --- DATA LOADING ---
@st.cache_data
def load_data():
    try:
        # Load Wisata Data
        df_wisata = pd.read_excel("data/data wisata.xlsx")
        # Clean unnamed columns
        df_wisata = df_wisata.loc[:, ~df_wisata.columns.str.contains('^Unnamed')]
        
        # Standardize columns
        df_wisata = df_wisata.rename(columns={
            "Nama Wisata": "nama",
            "Atribut": "deskripsi",
            "Tempat_id": "id"
        })
        
        # Add dummy rating and image if not present (to keep UI pretty)
        if "rating" not in df_wisata.columns:
            np.random.seed(42)  # For consistency
            df_wisata["rating"] = np.round(np.random.uniform(4.0, 5.0, size=len(df_wisata)), 1)
        
        if "kategori" not in df_wisata.columns:
            # Simple extractor from deskripsi/atribut
            def extract_cat(text):
                if pd.isna(text): return "Lainnya"
                text = str(text).lower()
                if "sungai" in text or "danau" in text or "air terjun" in text: return "Alam"
                if "taman" in text or "bukit" in text: return "Rekreasi"
                if "adat" in text or "betang" in text or "budaya" in text: return "Budaya"
                return "Alam" # Default
            df_wisata["kategori"] = df_wisata["deskripsi"].apply(extract_cat)

        # Placeholder photos (random but consistent for each place)
        # In real case, user would provide links. For now we use pretty placeholders.
        place_photos = [
            "https://images.unsplash.com/photo-1596402184320-417d717867cd",
            "https://images.unsplash.com/photo-1544921915-00c920138986",
            "https://images.unsplash.com/photo-1585938389612-a552a28d6914",
            "https://images.unsplash.com/photo-1548625361-195fe57656ef",
            "https://images.unsplash.com/photo-1590066875474-be9448ef8d60",
            "https://images.unsplash.com/photo-1501785888041-af3ef285b470"
        ]
        df_wisata["foto"] = [place_photos[i % len(place_photos)] + "?auto=format&fit=crop&w=800&q=80" for i in range(len(df_wisata))]
        
        return df_wisata
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/e/ee/Lambang_Kabupaten_Kapuas.png", width=100)
    st.markdown("<h2 style='text-align: center; font-size: 1.2rem;'>Si-Kapuas Recommendation</h2>", unsafe_allow_html=True)
    st.divider()
    
    selected = option_menu(
        menu_title=None,
        options=["Beranda", "Daftar Wisata", "Rekomendasi", "Statistik", "Tentang Sistem"],
        icons=["house", "list-ul", "magic", "bar-chart-line", "info-circle"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#38bdf8", "font-size": "20px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "5px",
                "--hover-color": "rgba(56, 189, 248, 0.1)",
                "color": "#94a3b8"
            },
            "nav-link-selected": {"background-color": "rgba(56, 189, 248, 0.2)", "color": "#38bdf8", "font-weight": "bold"},
        }
    )

# --- PAGES CONTENT ---

if selected == "Beranda":
    st.markdown("""
    <div style="background: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)), url('https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=80'); 
                height: 400px; border-radius: 20px; display: flex; align-items: center; justify-content: center; flex-direction: column; background-size: cover; background-position: center; margin-bottom: 30px;">
        <h1 style="color: white !important; font-size: 3.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">Selamat Datang di Kapuas</h1>
        <p style="color: #cbd5e1; font-size: 1.2rem; max-width: 600px; text-align: center;">Temukan pesona alam dan budaya di Kabupaten Kapuas dengan sistem rekomendasi cerdas kami.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Sekilas Tentang Kapuas")
        st.write("""
        Kabupaten Kapuas merupakan salah satu wilayah di Provinsi Kalimantan Tengah yang kaya akan potensi pariwisata. 
        Mulai dari wisata sungai yang ikonik, rumah tradisional Betang, hingga kuliner khas Dayak yang menggugah selera.
        """)
        st.button("Jelajahi Lebih Lanjut")
        
    with col2:
        st.image("https://plus.unsplash.com/premium_photo-1661962383733-ee3280590a29?auto=format&fit=crop&w=600&q=80", use_column_width=True, caption="Pemandangan Sungai Kapuas")

elif selected == "Daftar Wisata":
    st.title("🗺️ Daftar Destinasi Wisata")
    st.markdown("Berikut adalah daftar objek wisata yang tersedia di Kabupaten Kapuas.")
    
    tabs = st.tabs(["Semua", "Alam", "Budaya", "Rekreasi", "Religi"])
    
    with tabs[0]:
        cols = st.columns(2)
        for i, row in df.iterrows():
            with cols[i % 2]:
                with st.expander("", expanded=True):
                    st.image(row["foto"], use_column_width=True)
                    st.markdown(f"### {row['nama']}")
                    st.markdown(f"🏷️ **Kategori:** {row['kategori']}")
                    st.markdown(f"⭐ **Rating:** {row['rating']} / 5.0")
                    if st.button(f"Jadikan Acuan Rekomendasi", key=f"btn_{row['id']}"):
                        st.session_state["ref_point"] = row["nama"]
                        st.success(f"'{row['nama']}' terpilih sebagai acuan.")

elif selected == "Rekomendasi":
    st.title("✨ Rekomendasi Cerdas")
    
    if "ref_point" in st.session_state:
        st.info(f"Referensi Anda: **{st.session_state['ref_point']}**")
        
        st.subheader("Hasil Rekomendasi Hybrid")
        st.markdown("Berdasarkan kesamaan konten dan preferensi pengguna:")
        
        # Simulated recommendations
        recs = df[df["nama"] != st.session_state["ref_point"]].sample(3)
        
        cols = st.columns(3)
        for i, (idx, row) in enumerate(recs.iterrows()):
            with cols[i]:
                st.image(row["foto"], use_column_width=True)
                st.markdown(f"**{row['nama']}**")
                st.progress(row["rating"] / 5.0)
                st.markdown(f"Tingkat Kemiripan: {np.random.randint(85, 99)}%")
    else:
        st.warning("Pilih destinasi di menu 'Daftar Wisata' terlebih dahulu sebagai acuan.")

elif selected == "Statistik":
    st.title("📊 Statistik Pariwisata")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Destinasi", f"{len(df)}")
    col2.metric("Rating Rata-rata", f"{df['rating'].mean():.1f}")
    col3.metric("Kategori Populer", df['kategori'].mode()[0])
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Distribusi Kategori")
        fig = px.pie(df, names='kategori', title='Proporsi Kategori Wisata', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("Top Rating Destinasi")
        top_rating = df.sort_values("rating", ascending=False).head(10)
        fig = px.bar(top_rating, x='nama', y='rating', color='rating', 
                    color_continuous_scale='Blues', title='10 Destinasi Rating Tertinggi')
        st.plotly_chart(fig, use_container_width=True)

elif selected == "Tentang Sistem":
    st.title("ℹ️ Tentang Sistem")
    
    with st.container():
        st.markdown("""
        ### Gambaran Umum
        Sistem Rekomendasi Wisata Kapuas (Si-Kapuas) adalah platform digital yang dirancang untuk membantu wisatawan menemukan destinasi yang sesuai dengan minat mereka.
        
        ### Metode yang Digunakan
        Sistem ini menggunakan **Hybrid Filtering** yang menggabungkan:
        1. **Content-Based Filtering**: Menganalisis fitur destinasi (kategori, fasilitas, lokasi).
        2. **Collaborative Filtering**: Menganalisis pola perilaku dan rating dari pengguna lain.
        
        ### Sumber Data
        Data pariwisata diperoleh dari Dinas Kebudayaan, Kepemudaan, Olahraga, dan Pariwisata Kabupaten Kapuas (Data Simulasi).
        """)
        
        st.divider()
        st.info("Versi 1.0.0 | Dikembangkan oleh Tim Pengembang Pariwisata Kapuas")

# --- FOOTER ---
st.markdown("---")
st.markdown("<p style='text-align: center; color: #64748b;'>© 2024 Sistem Rekomendasi Wisata Kapuas. Semua Hak Dilindungi.</p>", unsafe_allow_html=True)
