import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from utils.file_manager import get_data_path
from core.ai_skills import ALL_SKILLS

load_dotenv(override=True)

class EldiruAIChat:
    def __init__(self):
        self.model = None
        self.chat_session = None
        self.reload_api_key()

    def reload_api_key(self):
        load_dotenv(override=True)
        api_key = os.getenv("Gemini")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash', tools=ALL_SKILLS)
            self._init_chat()
        else:
            self.model = None
            self.chat_session = None

    def _get_context(self):
        try:
            filepath = os.path.join(get_data_path(), "courses_data.json")
            with open(filepath, "r", encoding="utf-8") as f:
                courses = json.load(f)
            
            summary = "Berikut adalah daftar tugas saya saat ini dari sistem Eldiru (Moodle):\n"
            for c in courses:
                summary += f"\nMata Kuliah: {c['name']}\n"
                assignments = c.get("assignments", [])
                if not assignments:
                    summary += "- Tidak ada tugas.\n"
                for a in assignments:
                    due = a.get("due_date", "Tidak ada tenggat")
                    status = a.get("submission_status", "Belum dinilai")
                    desc = a.get("description", "Tidak ada deskripsi")
                    # Batasi deskripsi hingga 1000 karakter agar tidak memakan terlalu banyak token jika teksnya terlalu panjang
                    if len(desc) > 1000: desc = desc[:1000] + "..."
                    desc = desc.replace("\n", " ") # Hapus newline agar format tidak berantakan
                    
                    summary += f"- {a.get('name')}: Tenggat {due} (Status: {status[:50]})\n"
                    summary += f"  Deskripsi: {desc}\n"
                    
            summary += "\nKamu adalah asisten pintar untuk membantu saya mengerjakan tugas kuliah, mengingatkan deadline, dan mendiskusikan materi. Gunakan informasi tugas di atas jika saya bertanya soal tugas atau deadline."
            return summary
        except Exception as e:
            return "Kamu adalah asisten pintar untuk membantu tugas kuliah mahasiswa."

    def _init_chat(self):
        if self.model:
            # Mulai sesi chat baru
            self.chat_session = self.model.start_chat(history=[])
            # Masukkan context secara diam-diam sebagai pesan pertama dari user, lalu AI merespons "mengerti".
            # Karena Gemini tidak punya system instruction yang kuat di v1 biasa, kita inject di awal.
            context = self._get_context()
            try:
                self.chat_session.send_message(context)
            except:
                pass

    def send_message(self, message):
        if not self.chat_session:
            return "API Key Gemini belum diatur atau koneksi gagal."
            
        try:
            response = self.chat_session.send_message(message)
            return response.text
        except Exception as e:
            return f"Terjadi kesalahan: {str(e)}"
