import os
import glob
import json
import shutil
import requests
from datetime import datetime
from PyPDF2 import PdfReader
from utils.file_manager import get_doc_path

# Global callback for pomodoro (diatur oleh dashboard.py nanti)
POMODORO_CALLBACK = None

def baca_ringkas_materi(mata_kuliah: str, kata_kunci_file: str) -> str:
    """
    Membaca isi teks dari file PDF materi kuliah yang sudah diunduh sebelumnya.
    Gunakan fungsi ini hanya jika pengguna meminta untuk merangkum atau membaca isi PDF.
    
    Args:
        mata_kuliah: Nama mata kuliah (misal: "Data Mining A").
        kata_kunci_file: Sebagian atau seluruh nama file PDF (misal: "Kuis").
    """
    try:
        base_path = get_doc_path()
        # Mencari folder mata kuliah yang mendekati
        mk_dirs = [d for d in os.listdir(base_path) if mata_kuliah.lower() in d.lower()]
        if not mk_dirs:
            return f"Error: Folder mata kuliah yang mengandung kata '{mata_kuliah}' tidak ditemukan."
            
        target_dir = os.path.join(base_path, mk_dirs[0])
        pdf_files = glob.glob(f"{target_dir}/**/*.pdf", recursive=True)
        
        target_file = None
        for pf in pdf_files:
            if kata_kunci_file.lower() in os.path.basename(pf).lower():
                target_file = pf
                break
                
        if not target_file:
            return f"Error: File PDF dengan kata kunci '{kata_kunci_file}' tidak ditemukan di {mk_dirs[0]}."
            
        reader = PdfReader(target_file)
        text_content = ""
        # Ambil max 5 halaman pertama agar tidak terlalu panjang
        for i, page in enumerate(reader.pages):
            if i >= 5: break
            text_content += page.extract_text() + "\n"
            
        return f"Isi dari {os.path.basename(target_file)}:\n{text_content[:8000]}"
    except Exception as e:
        return f"Terjadi kesalahan saat membaca PDF: {str(e)}"

def tambahkan_ke_kalender(nama_tugas: str, tanggal_waktu_str: str) -> str:
    """
    Membuat file kalender (.ics) dan membukanya otomatis agar jadwal tersimpan di Windows Calendar.
    Gunakan jika pengguna meminta untuk mengingatkan atau menjadwalkan sesuatu.
    
    Args:
        nama_tugas: Judul pengingat atau nama tugas.
        tanggal_waktu_str: Tanggal dan waktu dengan format YYYYMMDDTHHMMSS (misal: "20260614T190000").
    """
    try:
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//EldiruKu//AI Assistant//EN
BEGIN:VEVENT
SUMMARY:{nama_tugas}
DTSTART:{tanggal_waktu_str}
DTEND:{tanggal_waktu_str}
DESCRIPTION:Pengingat tugas yang dibuat oleh Eldiru AI.
END:VEVENT
END:VCALENDAR"""
        
        import tempfile
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, "jadwal_tugas.ics")
        with open(file_path, "w") as f:
            f.write(ics_content)
            
        os.startfile(file_path)
        return "Jadwal berhasil dibuat dan dibuka. Beri tahu pengguna untuk mengklik Save pada aplikasi kalender."
    except Exception as e:
        return f"Gagal membuat jadwal kalender: {str(e)}"

def mulai_mode_fokus(menit: int) -> str:
    """
    Memulai hitung mundur waktu belajar (Pomodoro Timer) pada layar aplikasi.
    Gunakan saat pengguna meminta untuk fokus mengerjakan tugas.
    
    Args:
        menit: Lama waktu fokus dalam satuan menit.
    """
    if POMODORO_CALLBACK:
        try:
            POMODORO_CALLBACK(menit)
            return f"Timer Pomodoro untuk {menit} menit berhasil dijalankan."
        except Exception as e:
            return f"Gagal menjalankan timer: {str(e)}"
    return "Error: Sistem UI Pomodoro belum tersambung."

def cari_jurnal_akademik(topik: str) -> str:
    """
    Mencari referensi jurnal akademis internasional terbaru menggunakan CrossRef API.
    Gunakan jika pengguna meminta referensi, paper, atau jurnal ilmiah.
    
    Args:
        topik: Topik jurnal yang dicari dalam bahasa Inggris (misal: "machine learning agriculture").
    """
    try:
        url = f"https://api.crossref.org/works?query={topik}&select=title,author,URL,published-print&rows=3"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        items = data.get("message", {}).get("items", [])
        if not items:
            return "Tidak ada jurnal yang relevan ditemukan."
            
        result = "Berikut 3 jurnal teratas yang ditemukan:\n"
        for i, item in enumerate(items, 1):
            title = item.get("title", ["Tanpa Judul"])[0]
            url_link = item.get("URL", "Tidak ada link")
            result += f"{i}. {title}\nLink: {url_link}\n\n"
            
        return result
    except Exception as e:
        return f"Pencarian jurnal gagal: {str(e)}"

def rapikan_nama_file(nama_file_lama: str, nama_file_baru: str, mata_kuliah: str) -> str:
    """
    Merename file yang ada di folder Downloads dan memindahkannya ke folder tugas Moodle yang sesuai.
    Gunakan saat pengguna meminta untuk merapikan, merename, atau mengorganisir file tugasnya.
    
    Args:
        nama_file_lama: Nama file lama persis atau sebagian (misal: "Laporan_Akhir.pdf").
        nama_file_baru: Nama file baru yang diinginkan dosen (misal: "H1D024009_RPL_Tugas1.pdf").
        mata_kuliah: Nama mata kuliah untuk menaruh file tersebut (misal: "Rekayasa Perangkat Lunak").
    """
    try:
        downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        files = os.listdir(downloads_path)
        
        target_old_file = None
        for f in files:
            if nama_file_lama.lower() in f.lower():
                target_old_file = os.path.join(downloads_path, f)
                break
                
        if not target_old_file:
            return f"Error: File '{nama_file_lama}' tidak ditemukan di folder Downloads Anda."
            
        base_path = get_doc_path()
        mk_dirs = [d for d in os.listdir(base_path) if mata_kuliah.lower() in d.lower()]
        if not mk_dirs:
            return f"Error: Folder mata kuliah '{mata_kuliah}' tidak ada."
            
        dest_dir = os.path.join(base_path, mk_dirs[0], "Tugas_Yang_Dikirim")
        os.makedirs(dest_dir, exist_ok=True)
        
        dest_path = os.path.join(dest_dir, nama_file_baru)
        shutil.move(target_old_file, dest_path)
        
        return f"Sukses! File telah direname menjadi {nama_file_baru} dan disimpan di folder {mk_dirs[0]}/Tugas_Yang_Dikirim/."
    except Exception as e:
        return f"Gagal merapikan file: {str(e)}"

# Kumpulan semua tools untuk di-inject ke Gemini
ALL_SKILLS = [
    baca_ringkas_materi,
    tambahkan_ke_kalender,
    mulai_mode_fokus,
    cari_jurnal_akademik,
    rapikan_nama_file
]
