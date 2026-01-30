import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import wikipedia
from PIL import Image
from pypdf import PdfReader

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Jarvis IT Support Pro",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Jarvis: IT Support & Researcher")
st.markdown("""
**Asisten Pribadi Masbro:**
* 📸 **Vision:** Analisa screenshot error / foto hardware.
* 📄 **Dokumen:** Tanya jawab dari manual book / SOP (PDF).
* 🌐 **Internet:** Riset otomatis jika data lokal tidak ada.
""")

# 2. LOGIKA API KEY OTOMATIS (AUTO-LOGIN)
# Cek apakah ada kunci di "Brankas" Streamlit (Secrets)
api_key = None

if "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]
    with st.sidebar:
        st.header("🔐 Status Keamanan")
        st.success("✅ API Key Terdeteksi Otomatis!")
else:
    # Jika tidak ada di secrets, minta input manual
    with st.sidebar:
        st.header("🔑 Login Manual")
        api_key = st.text_input("Masukkan Google API Key:", type="password")
        st.caption("Tips: Masukkan key di 'Secrets' biar gak perlu ketik terus.")

# Jika API Key belum ada, stop program
if not api_key:
    st.warning("⚠️ Silakan masukkan API Key di sidebar kiri untuk mengaktifkan Jarvis.")
    st.stop()

# 3. KONFIGURASI AI
try:
    genai.configure(api_key=api_key)
    # Kita pakai model Flash Latest yang stabil & kuota aman
    model = genai.GenerativeModel('gemini-flash-latest')
except Exception as e:
    st.error(f"Error Konfigurasi API: {e}")
    st.stop()

# 4. SIDEBAR - UPLOAD FILE
with st.sidebar:
    st.divider()
    st.header("📂 Upload Data")
    
    # A. Upload Gambar
    img_file = st.file_uploader("📸 Foto Error / Hardware:", type=["jpg", "png", "jpeg"])
    if img_file:
        st.image(img_file, caption="Preview Gambar", use_container_width=True)
    
    # B. Upload PDF
    pdf_file = st.file_uploader("📄 Manual Book / SOP (PDF):", type=["pdf"])
    pdf_text = ""
    
    if pdf_file:
        with st.spinner("Sedang membaca PDF..."):
            try:
                reader = PdfReader(pdf_file)
                # Ambil teks dari semua halaman
                for page in reader.pages:
                    pdf_text += page.extract_text()
                st.success(f"✅ PDF Terbaca! ({len(reader.pages)} Halaman)")
            except Exception as e:
                st.error(f"Gagal baca PDF: {e}")

# 5. FUNGSI PENCARI INTERNET (FALLBACK)
def cari_internet(query):
    """Cari Google + Wiki kalau gak ada data lokal"""
    info = ""
    try:
        # Cari DuckDuckGo
        res = DDGS().text(query, max_results=3)
        if res:
            info += "\n**DARI GOOGLE:**\n"
            for r in res:
                info += f"- {r['title']}: {r['body']}\n"
        
        # Cari Wikipedia
        wikipedia.set_lang("id")
        try:
            wiki_res = wikipedia.search(query)
            if wiki_res:
                page = wikipedia.page(wiki_res[0], auto_suggest=True)
                info += f"\n**DARI WIKIPEDIA:**\n{page.summary[0:800]}..."
        except:
            pass # Kalau wiki error, lanjut aja
            
    except Exception as e:
        return f"Error Internet: {e}"
    
    return info if info else "Tidak ditemukan data di internet."

# 6. UI CHAT UTAMA
if "messages" not in st.session_state:
    st.session_state.messages = []

# Tampilkan history chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input Pertanyaan User
user_query = st.chat_input("Tanya Jarvis tentang error, dokumen, atau internet...")

if user_query:
    # Simpan chat user
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # PROSES JAWABAN
    with st.chat_message("assistant"):
        with st.spinner("🤖 Jarvis sedang menganalisa..."):
            try:
                prompt_parts = []
                
                # BAGIAN A: PERAN (SYSTEM PROMPT)
                intro_prompt = """
                Kamu adalah IT Support Specialist yang cerdas dan solutif.
                Tugasmu membantu user menyelesaikan masalah teknis komputer, jaringan, atau hardware.
                Gunakan bahasa Indonesia yang profesional namun mudah dimengerti.
                """
                prompt_parts.append(intro_prompt)
                
                # BAGIAN B: KONTEKS PDF (Prioritas 1)
                if pdf_text:
                    st.info("💡 Menjawab berdasarkan PDF Dokumen.")
                    prompt_parts.append(f"INSTRUKSI: Jawab pertanyaan user HANYA berdasarkan dokumen ini:\n\n{pdf_text}")
                
                # BAGIAN C: KONTEKS INTERNET (Prioritas 2 - Jika PDF kosong & Gambar kosong)
                elif not pdf_text and not img_file:
                    st.info("🌐 Mencari informasi di Internet...")
                    web_data = cari_internet(user_query)
                    prompt_parts.append(f"DATA RSET INTERNET:\n{web_data}\n\nINSTRUKSI: Gunakan data ini untuk menjawab.")
                
                # BAGIAN D: PERTANYAAN USER
                prompt_parts.append(f"\nPERTANYAAN USER: {user_query}")
                
                # BAGIAN E: GAMBAR (Jika ada)
                if img_file:
                    st.info("📸 Menganalisa Gambar Visual...")
                    img_data = Image.open(img_file)
                    # Masukkan gambar ke list prompt
                    prompt_parts.append(img_data)
                    prompt_parts.append("Instruksi Visual: Analisa gambar di atas. Jelaskan error apa atau perangkat apa ini, lalu berikan solusinya.")
                
                # EKSEKUSI GEMINI
                response = model.generate_content(prompt_parts)
                jawaban = response.text
                
                # Tampilkan
                st.markdown(jawaban)
                st.session_state.messages.append({"role": "assistant", "content": jawaban})
                
            except Exception as e:
                st.error(f"Waduh Error Masbro: {e}")
