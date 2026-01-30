import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import wikipedia
from PIL import Image
from pypdf import PdfReader # <-- Mainan baru kita

# 1. KONFIGURASI HALAMAN
st.set_page_config(page_title="Jarvis IT Support", page_icon="🤖", layout="wide")
st.title("🤖 Jarvis: Asisten IT Support (All-in-One)")
st.markdown("""
**Fitur Masbro:**
1. 📸 **Vision:** Upload foto error/kabel.
2. 📄 **Dokumen:** Upload PDF Manual/SOP.
3. 🌐 **Web:** Kalau gak ada file, saya cari di internet.
""")

# 2. SIDEBAR (PUSAT KONTROL)
with st.sidebar:
    st.header("⚙️ Konfigurasi")
    api_key = st.text_input("Kunci Google API:", type="password")
    
    st.divider()
    st.header("📂 Upload Data")
    
    # Upload Gambar
    img_file = st.file_uploader("📸 Upload Foto Error:", type=["jpg", "png", "jpeg"])
    if img_file:
        st.image(img_file, caption="Preview Gambar", use_container_width=True)
    
    # Upload PDF
    pdf_file = st.file_uploader("📄 Upload Manual/SOP (PDF):", type=["pdf"])
    pdf_text = ""
    if pdf_file:
        with st.spinner("Sedang membaca PDF..."):
            try:
                reader = PdfReader(pdf_file)
                # Gabungkan teks dari semua halaman
                for page in reader.pages:
                    pdf_text += page.extract_text()
                st.success(f"PDF Terbaca! ({len(reader.pages)} Halaman)")
            except Exception as e:
                st.error("PDF Gagal dibaca (Mungkin terenkripsi).")

if not api_key:
    st.warning("⚠️ Masukkan API Key dulu di sidebar kiri!")
    st.stop()

# 3. KONFIGURASI AI
try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-flash-latest')
except Exception as e:
    st.error(f"Error Config: {e}")
    st.stop()

# 4. FUNGSI WEB SEARCH (FALLBACK)
def cari_internet(query):
    """Cari Google + Wiki kalau gak ada PDF"""
    info = ""
    try:
        # Google
        res = DDGS().text(query, max_results=3)
        if res:
            info += "\n**DARI GOOGLE:**\n"
            for r in res:
                info += f"- {r['title']}: {r['body']}\n"
        
        # Wiki
        wikipedia.set_lang("id")
        wiki_res = wikipedia.search(query)
        if wiki_res:
            page = wikipedia.page(wiki_res[0], auto_suggest=True)
            info += f"\n**DARI WIKIPEDIA:**\n{page.summary[0:500]}..."
            
    except Exception as e:
        return f"Error Internet: {e}"
    return info

# 5. UI CHAT UTAMA
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input User
user_query = st.chat_input("Tanya masalah IT hari ini...")

if user_query:
    # Simpan chat user
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # PROSES JAWABAN
    with st.chat_message("assistant"):
        with st.spinner("🤖 Jarvis sedang mikir keras..."):
            try:
                prompt_parts = []
                
                # BAGIAN 1: PERAN
                intro_prompt = """
                Kamu adalah IT Support Expert senior. Jawab to-the-point, teknis tapi mudah dimengerti.
                """
                prompt_parts.append(intro_prompt)
                
                # BAGIAN 2: KONTEKS PDF (Kalau ada)
                if pdf_text:
                    st.info("💡 Menjawab berdasarkan PDF Manual yang diupload.")
                    prompt_parts.append(f"GUNAKAN INFORMASI DARI MANUAL BERIKUT UNTUK MENJAWAB:\n\n{pdf_text}")
                
                # BAGIAN 3: KONTEKS INTERNET (Kalau PDF gak ada)
                elif not pdf_text and not img_file:
                    st.info("🌐 Mencari jawaban di Internet...")
                    web_data = cari_internet(user_query)
                    prompt_parts.append(f"DATA INTERNET:\n{web_data}")
                
                # BAGIAN 4: PERTANYAAN USER
                prompt_parts.append(f"\nPERTANYAAN USER: {user_query}")
                
                # BAGIAN 5: GAMBAR (Kalau ada)
                if img_file:
                    st.info("📸 Menganalisa Gambar...")
                    img_data = Image.open(img_file)
                    prompt_parts.append(img_data)
                
                # KIRIM SEMUA KE GEMINI
                response = model.generate_content(prompt_parts)
                jawaban = response.text
                
                st.markdown(jawaban)
                st.session_state.messages.append({"role": "assistant", "content": jawaban})
                
            except Exception as e:
                st.error(f"Error AI: {e}")