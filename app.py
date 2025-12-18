import streamlit as st
import os
import requests
from dotenv import load_dotenv
from groq import Groq
from bs4 import BeautifulSoup  # <-- Library baru untuk bedah HTML

# 1. Konfigurasi Halaman
st.set_page_config(page_title="TikTok Script Generator Pro", page_icon="🎬", layout="wide")

# 2. Load Environment Variables
load_dotenv(override=True)
news_api_key = os.getenv("NEWS_API_KEY")
groq_key = os.getenv("GROQ_API_KEY")

if groq_key:
    groq_client = Groq(api_key=groq_key)
else:
    st.error("⚠️ API Key Groq tidak ditemukan di file .env")
    st.stop()

# Session State untuk Memory
if "history" not in st.session_state:
    st.session_state.history = []

# --- FUNGSI 1: SCRAPING URL (FITUR BARU) ---
def scrape_article(url):
    # Header palsu agar kita tidak dianggap bot jahat oleh website target
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Cek error 404/403
        
        # Bedah HTML nya
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Ambil semua teks paragraf <p>
        paragraphs = soup.find_all('p')
        text_content = "\n".join([p.get_text() for p in paragraphs])
        
        # Potong jika terlalu panjang (agar hemat token AI)
        return text_content[:5000] 
        
    except Exception as e:
        return f"Error: {str(e)}"

# --- FUNGSI 2: NEWS API (LAMA) ---
def get_latest_news(topic):
    url = f"https://newsapi.org/v2/everything?q={topic}&sortBy=publishedAt&pageSize=3&language=en&apiKey={news_api_key}"
    try:
        response = requests.get(url)
        data = response.json()
        if data["status"] != "ok" or data["totalResults"] == 0:
            return None
        news_summary = ""
        for i, article in enumerate(data["articles"]):
            news_summary += f"{i+1}. {article['title']} - {article['description']}\n"
        return news_summary
    except Exception:
        return None

# --- FUNGSI 3: GENERATE SCRIPT (OTAK AI) ---
def generate_tiktok_script(source_text, style, source_type="news"):
    system_prompt = f"""
    You are a professional TikTok Content Strategist. 
    Create a viral 60-second video script in Indonesian.
    Style: {style}
    Structure: [HOOK], [CONTENT], [CTA].
    """
    
    # Prompt menyesuaikan sumber data
    if source_type == "url":
        user_prompt = f"Source Article Content:\n{source_text}\n\nCreate a script based on this article."
    else:
        user_prompt = f"News Topic Data:\n{source_text}\n\nCreate a script based on these news summaries."
    
    chat_completion = groq_client.chat.completions.create(
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content

# --- TAMPILAN UI ---
st.title("🎬 AI Viral Content Generator V2")
st.markdown("---")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("⚙️ Sumber Data")
    
    # TAB MENU PILIHAN
    tab1, tab2 = st.tabs(["🔍 Cari Topik", "🔗 Input URL"])
    
    active_tab = "topic"
    input_data = ""
    
    with tab1:
        topic_input = st.text_input("Cari Topik Berita:", placeholder="Misal: Bitcoin")
        if topic_input:
            active_tab = "topic"
            input_data = topic_input

    with tab2:
        url_input = st.text_input("Paste Link Artikel:", placeholder="https://kompas.com/...")
        if url_input:
            active_tab = "url"
            input_data = url_input

    gaya_bahasa = st.selectbox("Gaya Bahasa:", ["Anak Jaksel", "Formal", "Lucu & Sarkas", "Storytelling"])
    generate_btn = st.button("🚀 Generate Script", type="primary")

    # Riwayat
    st.divider()
    st.subheader("🕒 History")
    for item in reversed(st.session_state.history[-5:]):
        st.caption(f"• {item['topik'][:30]}...")

with col2:
    if generate_btn and input_data:
        with st.spinner('Sedang bekerja...'):
            
            final_context = ""
            
            # LOGIKA PENCABANGAN
            if active_tab == "topic":
                st.info(f"Mencari berita tentang: {input_data}")
                final_context = get_latest_news(input_data)
                if not final_context:
                    st.error("Berita tidak ditemukan.")
                    st.stop()
            else:
                st.info(f"Membaca artikel dari URL...")
                scraped_text = scrape_article(input_data)
                if "Error" in scraped_text:
                    st.error(f"Gagal membaca URL: {scraped_text}")
                    st.stop()
                final_context = scraped_text
                with st.expander("Lihat Isi Artikel yang Dibaca"):
                    st.text(final_context[:1000] + "...")

            # Generate
            script_result = generate_tiktok_script(final_context, gaya_bahasa, active_tab)
            
            # Simpan Memory
            st.session_state.history.append({"topik": input_data, "script": script_result})
            
            st.success("✅ Script Selesai!")
            st.text_area("Naskah:", value=script_result, height=450)
            
            st.download_button("📥 Download .txt", script_result, f"script.txt")
            
    elif generate_btn and not input_data:
        st.warning("Isi dulu kolom topik atau URL nya!")
    else:
        st.info("👈 Pilih Tab 'Cari Topik' atau 'Input URL' di kiri.")