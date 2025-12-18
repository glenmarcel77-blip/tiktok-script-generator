import os
import requests
from dotenv import load_dotenv
from groq import Groq

# --- BAGIAN PERBAIKAN ---
# 1. Paksa Python baca ulang file .env (override=True)
load_dotenv(override=True)

news_key_check = os.getenv("NEWS_API_KEY")
groq_key_check = os.getenv("GROQ_API_KEY")

print("--- DIAGNOSA KUNCI ---")
if groq_key_check:
    # Kita intip 4 huruf awal, harusnya 'gsk_'
    print(f"🔑 Kunci Groq terbaca: {groq_key_check[:4]}...")
    if not groq_key_check.startswith("gsk_"):
        print("⚠️ PERINGATAN: Kunci Groq sepertinya salah format! Harusnya diawali 'gsk_'")
else:
    print("❌ Kunci Groq TIDAK terbaca (None). Cek nama variabel di .env")
print("----------------------\n")

# Inisialisasi Client
groq_client = Groq(api_key=groq_key_check)
# ------------------------

# --- FUNGSI 1: MENCARI BERITA ---
def get_latest_news(topic):
    print(f"🕵️  Sedang mencari berita tentang: {topic}...")
    url = f"https://newsapi.org/v2/everything?q={topic}&sortBy=publishedAt&pageSize=3&language=en&apiKey={news_key_check}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if data["status"] != "ok":
            print(f"❌ Error NewsAPI: {data.get('message')}")
            return None
            
        if data["totalResults"] == 0:
            return None

        news_summary = ""
        for i, article in enumerate(data["articles"]):
            news_summary += f"{i+1}. {article['title']} - {article['description']}\n"
        return news_summary

    except Exception as e:
        print(f"Error mengambil berita: {e}")
        return None

# --- FUNGSI 2: MEMBUAT SCRIPT (GROQ - MODEL BARU) ---
def generate_tiktok_script(topic, news_data):
    print("⚡ Sedang meminta Groq (Llama 3.3) membuat script...")
    
    system_prompt = """
    You are a professional TikTok Content Strategist. 
    Create a viral 60-second video script in Indonesian mixed with slang.
    Structure: [HOOK], [CONTENT], [CTA].
    """
    
    user_prompt = f"Topic: {topic}\nNews Data:\n{news_data}"

    chat_completion = groq_client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        # INI BAGIAN YANG KITA PERBAIKI:
        model="llama-3.3-70b-versatile", 
    )
    
    return chat_completion.choices[0].message.content

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    topik = input("Topik: ")
    raw_news = get_latest_news(topik)
    
    if raw_news:
        try:
            final_script = generate_tiktok_script(topik, raw_news)
            print("\n" + "="*40)
            print(final_script)
            print("="*40)
        except Exception as e:
            print(f"\n❌ MASIH ERROR DI GROQ: {e}")
            print("Saran: Coba buat API Key baru di console.groq.com")
    else:
        print("❌ Tidak ada berita.")