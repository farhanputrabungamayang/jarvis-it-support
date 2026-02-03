import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import wikipedia
from PIL import Image
from pypdf import PdfReader
from gtts import gTTS 
import io 

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Jarvis Pro (Voice + Memory)",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Jarvis Pro: Asisten IT Cerdas")
st.markdown("""
**Fitur Lengkap:**
* 🧠 **Ingatan:** Saya ingat obrolan sebelumnya.
* 🗣️ **Voice:** Saya bisa ngomong (Text-to-Speech).
* 📸 **Vision:** Analisa foto error/hardware.
* 📄 **Dokumen:** Baca PDF Manual/SOP.
* 🌐 **Internet:** Browsing otomatis.
""")

# 2. LOGIKA API KEY OTOMATIS
api_key = None
if "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]
    with st.sidebar:
        st.header("🔐 Status")
        st.success("✅ Auto-Login Sukses!")
else:
    with st.sidebar:
        st.header("🔑 Login")
        api_key = st.text_input("API Key:", type="password")

if not api_key:
    st.warning("⚠️ Masukkan API Key dulu.")
    st.stop()

# 3. KONFIGURASI AI
try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-flash-latest')
except Exception as e:
    st.error(f"Error Config: {e}")
    st.stop()

# 4. FUNGSI SUARA (TEXT TO SPEECH)
def teks_ke_suara(teks):
    """Mengubah teks jadi audio player"""
    try:
        # Bersihkan teks dari simbol aneh biar bacanya lancar
        teks_bersih = teks.replace("*", "").replace("#", "").replace("- ", "")
        
        # Convert pakai gTTS (Bahasa Indonesia)
        tts = gTTS(text=teks_bersih, lang='id')
        
        # Simpan ke memori
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        
        return audio_stream
    except Exception as e:
        st.warning(f"Gagal memproses suara: {e}")
        return None

# 5. FUNGSI PENCARI
def cari_internet(query):
    info = ""
    try:
        res = DDGS().text(query, max_results=3)
        if res:
            info += "\n**GOOGLE:**\n"
            for r in res:
                info += f"- {r['title']}: {r['body']}\n"
        
        wikipedia.set_lang("id")
        try:
            wiki_res = wikipedia.search(query)
            if wiki_res:
                page = wikipedia.page(wiki_res[0], auto_suggest=True)
                info += f"\n**WIKI:**\n{page.summary[0:800]}..."
        except:
            pass
    except Exception as e:
        return f"Error Internet: {e}"
    return info if info else "Tidak ditemukan data."

# 6. SIDEBAR UPLOAD
with st.sidebar:
    st.divider()
    st.header("📂 Upload File")
    
    # Upload Gambar
    img_file = st.file_uploader("📸 Foto Error:", type=["jpg", "png", "jpeg"])
    if img_file:
        st.image(img_file, width=200)
    
    # Upload PDF
    pdf_file = st.file_uploader("📄 PDF Manual:", type=["pdf"])
    pdf_text = ""
    if pdf_file:
        try:
            reader = PdfReader(pdf_file)
            for page in reader.pages:
                pdf_text += page.extract_text()
            st.success(f"✅ PDF Terbaca: {len(reader.pages)} Hal")
        except:
            st.error("Gagal baca PDF")

    # Toggle Suara
    st.divider()
    pakai_suara = st.checkbox("🔊 Aktifkan Suara Jarvis", value=True)

# 7. CHAT UTAMA & LOGIKA MEMORI
if "messages" not in st.session_state:
    st.session_state.messages = []

# Tampilkan history chat di layar
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_query = st.chat_input("Ngobrol sama Jarvis...")

if user_query:
    # 1. Tampilkan pertanyaan user
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # 2. Proses Jawaban Jarvis
    with st.chat_message("assistant"):
        with st.spinner("Mikir..."):
            try:
                prompt_parts = []
                
                # A. INSTRUKSI UTAMA
                intro = """
                Kamu adalah Jarvis, asisten IT Support yang cerdas dan ramah.
                Tugasmu:
                1. Jawab pertanyaan user dengan solusi teknis yang tepat.
                2. PENTING: Ingat konteks percakapan sebelumnya (History).
                3. Jawab singkat, padat, dan jelas.
                """
                prompt_parts.append(intro)
                
                # B. DATA PENDUKUNG (PDF / INTERNET)
                if pdf_text:
                    prompt_parts.append(f"GUNAKAN SUMBER PDF INI:\n{pdf_text}")
                elif not pdf_text and not img_file:
                    # Cuma cari internet kalau PDF kosong & Gambar kosong
                    data_net = cari_internet(user_query)
                    prompt_parts.append(f"SUMBER INTERNET:\n{data_net}")
                
                # C. SISIPKAN MEMORI (HISTORY CHAT) -- BAGIAN PENTING --
                # Kita ambil 4 percakapan terakhir biar dia 'ingat'
                riwayat_chat = ""
                for msg in st.session_state.messages[-4:]: 
                    role = "User" if msg["role"] == "user" else "Jarvis"
                    riwayat_chat += f"{role}: {msg['content']}\n"
                
                prompt_parts.append(f"RIWAYAT PERCAKAPAN TERAKHIR:\n{riwayat_chat}")
                
                # D. PERTANYAAN BARU
                prompt_parts.append(f"PERTANYAAN BARU USER: {user_query}")
                
                # E. GAMBAR (Jika ada)
                if img_file:
                    img = Image.open(img_file)
                    prompt_parts.append(img)
                    prompt_parts.append("Analisa gambar ini dan berikan solusi.")
                
                # F. EKSEKUSI GEMINI
                response = model.generate_content(prompt_parts)
                jawaban = response.text
                
                # Tampilkan Teks
                st.markdown(jawaban)
                st.session_state.messages.append({"role": "assistant", "content": jawaban})
                
                # G. MAINKAN SUARA (JIKA DIAKTIFKAN)
                if pakai_suara:
                    with st.spinner("🎙️ Membuat suara..."):
                        audio_data = teks_ke_suara(jawaban)
                        if audio_data:
                            st.audio(audio_data, format="audio/mp3", start_time=0)

            except Exception as e:
                st.error(f"Waduh Error: {e}")