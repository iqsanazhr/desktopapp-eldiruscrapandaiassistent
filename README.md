# EldiruKu Academic Dashboard 🎓

EldiruKu adalah aplikasi desktop Windows mutakhir yang mengotomatisasi ekstraksi (scraping) tenggat waktu tugas dari platform Eldiru Unsoed, dilengkapi dengan kalender visual interaktif, manajemen notifikasi *overdue*, serta asisten AI Gemini untuk memandu produktivitas mahasiswa.

## 🌟 Fitur Utama
1. **Automated Scraping (Moodle)**: Masuk dan mengekstrak jadwal, tugas, dan detail kelas Anda secara otomatis.
2. **macOS Glassmorphism UI**: Antarmuka modern yang memanjakan mata, dibangun menggunakan React (Vite) & TailwindCSS, dibungkus secara *native* di Windows via PyWebView.
3. **Kalender Grid Interaktif**: Visualisasi tugas bulanan dengan sistem *color-coding*:
   - 🔴 **Tenggat**: Tugas yang sudah melewati batas waktu (*overdue*).
   - 🟡 **Bahaya**: Tugas genting (H-3 sebelum tenggat).
   - 🔵 **Aman**: Tugas reguler dengan batas waktu yang masih lama.
   - 🟢 **Selesai**: Tugas yang telah dikumpulkan.
4. **Asisten AI (Gemini Flash)**: Asisten virtual terintegrasi yang tahu detail dan deskripsi tugas Anda, siap membantu menjawab pertanyaan materi hingga memberikan saran akademik.
5. **Notifikasi Native Windows**: Sistem peringatan otomatis untuk tugas H-3 tanpa menggunakan *library* yang usang (100% Native PowerShell injection).

## 🛠️ Tech Stack
- **Backend**: Python 3.12 (PyWebView, PyInstaller, BeautifulSoup4, Requests).
- **Frontend**: React.js (Vite), TailwindCSS, Lucide-React.
- **AI Integration**: Google Generative AI (Gemini 2.5 Flash).

## 🚀 Cara Menjalankan (Development)
1. **Instalasi Dependensi Python**
   ```bash
   pip install -r requirements.txt
   ```
2. **Instalasi Dependensi Frontend**
   ```bash
   cd frontend
   npm install
   cd ..
   ```
3. **Menjalankan Mode Pengembangan (Hot-Reloading)**
   Jalankan server Vite terlebih dahulu di dalam direktori `frontend`:
   ```bash
   npm run dev
   ```
   Lalu di terminal lain, jalankan backend Python:
   ```bash
   python main.py
   ```

## 📦 Membangun Executable (.exe)
Anda dapat melakukan kompilasi seluruh aplikasi (Backend Python + Frontend React) menjadi satu *file* eksekusi mandiri `.exe` yang bisa dibagikan:

1. Pastikan Anda berada di direktori akar repositori.
2. Jalankan skrip *build*:
   ```bash
   python build_app.py
   ```
3. Skrip ini secara otomatis akan:
   - Menghapus hasil *build* sebelumnya.
   - Mengompilasi kode React (`npm run build`).
   - Membundel seluruh aplikasi menggunakan **PyInstaller** dengan ikon `eldiru.ico`.
4. Hasil *file* `EldiruKu.exe` akan tersedia di dalam direktori `dist/EldiruKu/`.

## ⚙️ Konfigurasi Environment
Buat file `.env` di *root* direktori untuk menyimpan kredensial dengan format:
```env
KORI_USERNAME=nim_anda
KORI_PASSWORD=password_anda
Gemini=api_key_gemini_anda
```
*(Atau Anda bisa mengisinya langsung dari tab **Pengaturan** di dalam UI aplikasi)*.

---
> Dibangun dengan arsitektur PyWebView untuk mengintegrasikan keandalan Python sebagai *scraper* dengan keindahan antarmuka web modern.
