[README.md](https://github.com/user-attachments/files/24961759/README.md)
# 🤖 Jarvis: Asisten IT Support Pintar

**Jarvis** adalah aplikasi asisten cerdas berbasis AI yang dirancang khusus untuk mempermudah pekerjaan IT Support. Aplikasi ini menggabungkan kemampuan **Computer Vision**, **Analisa Dokumen (PDF)**, dan **Riset Internet** dalam satu dashboard.

Ditenagai oleh **Google Gemini Flash (Latest)**, Jarvis bisa melihat screenshot error, membaca manual book setebal apapun, dan mencari solusi terkini dari internet.

🔗 **Live Demo:** [https://jarvis-it-support.streamlit.app/]

## 🔥 Fitur Utama

### 1. 👁️ Vision (Mata Dewa)
Upload foto layar error (BSOD), kabel semrawut, atau perangkat keras. Jarvis akan menganalisa gambar tersebut dan memberikan diagnosa serta solusi teknis.

### 2. 📄 Dokumen Chat (RAG)
Malas baca manual book printer atau router yang tebal? Upload file **PDF**-nya (SOP, Manual, Datasheet). Jarvis akan membaca seluruh isinya dan menjawab pertanyaanmu berdasarkan dokumen tersebut.

### 3. 🌐 Riset Internet Otomatis
Jika solusi tidak ditemukan di dokumen atau gambar, Jarvis otomatis mencari informasi terkini melalui **DuckDuckGo** dan **Wikipedia**, lalu merangkumnya untuk kamu.

### 4. 🔐 Keamanan Terintegrasi
Mendukung fitur `Streamlit Secrets` untuk penyimpanan API Key yang aman tanpa perlu input manual berulang kali.

---

## 🛠️ Cara Instalasi (Localhost)

Jika ingin menjalankan aplikasi ini di laptop sendiri:

1.  **Clone Repository**
    ```bash
    git clone [https://github.com/farhanputrabungamayang/jarvis-it-support.git](https://github.com/farhanputrabungamayang/jarvis-it-support.git)
    cd jarvis-it-support
    ```

2.  **Install Library**
    Pastikan Python sudah terinstall, lalu jalankan:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setting API Key (PENTING!)**
    Agar tidak perlu input password terus-menerus:
    * Buat folder baru bernama `.streamlit` di dalam folder project.
    * Buat file bernama `secrets.toml` di dalam folder tersebut.
    * Isi file dengan format:
      ```toml
      GOOGLE_API_KEY = "MASUKKAN_KEY_GEMINI_KAMU_DISINI"
      ```

4.  **Jalankan Aplikasi**
    ```bash
    streamlit run app.py
    ```

---

## ☁️ Cara Deploy ke Streamlit Cloud

1.  Upload codingan ke **GitHub**.
2.  Masuk ke [Streamlit Cloud](https://share.streamlit.io/).
3.  Buat aplikasi baru dan pilih repository GitHub kamu.
4.  **Setting Secrets di Cloud:**
    * Masuk ke Settings aplikasi di Streamlit Cloud.
    * Pilih menu **Secrets**.
    * Paste kode yang sama seperti di local:
      ```toml
      GOOGLE_API_KEY = "MASUKKAN_KEY_GEMINI_KAMU_DISINI"
      ```
5.  Deploy & Selesai! 🚀

---

## 🧠 Tech Stack

* **Bahasa:** Python
* **Framework:** Streamlit
* **AI Model:** Google Gemini 1.5 Flash (Latest)
* **Search Engine:** DuckDuckGo Search & Wikipedia API
* **Document Processing:** PyPDF
* **Image Processing:** Pillow (PIL)

---

**Dibuat dengan ❤️ dan Kopi oleh [Nama Masbro]**
