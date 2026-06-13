import os
import re
import csv
import json
from urllib.parse import urlparse, unquote

def get_base_path():
    # If compiled with pyinstaller, use the directory of the executable
    import sys
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_data_path():
    data_dir = os.path.join(get_base_path(), "data")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir

def get_doc_path():
    doc_dir = os.path.join(get_base_path(), "doc")
    os.makedirs(doc_dir, exist_ok=True)
    return doc_dir

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()

def download_pdf(session, url, course_name, file_type=""):
    safe_course = sanitize_filename(course_name)
    save_dir = os.path.join(get_doc_path(), safe_course)
    if file_type:
        save_dir = os.path.join(save_dir, file_type)
    os.makedirs(save_dir, exist_ok=True)
    
    try:
        resp = session.get(url, stream=True)
        resp.raise_for_status()
        
        filename = ""
        if "Content-Disposition" in resp.headers:
            cd = resp.headers["Content-Disposition"]
            match = re.search(r'filename="?([^"]+)"?', cd)
            if match:
                filename = match.group(1)
                
        if not filename:
            parsed = urlparse(url)
            filename = unquote(os.path.basename(parsed.path))
            
        if not filename or filename == "0":
            filename = f"document_{sanitize_filename(url[-10:])}.pdf"
            
        safe_filename = sanitize_filename(filename)
        save_path = os.path.join(save_dir, safe_filename)
        
        if os.path.exists(save_path):
            return save_path
            
        with open(save_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
                
        return save_path
    except Exception as e:
        print(f"      [!] Gagal mengunduh {url}: {e}")
        return None

def save_to_json(data, filename="courses_data.json"):
    filepath = os.path.join(get_data_path(), filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return filepath

def load_json(filename="courses_data.json"):
    filepath = os.path.join(get_data_path(), filename)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def save_to_csv(courses, filename="courses_data.csv"):
    filepath = os.path.join(get_data_path(), filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Mata Kuliah", "ID Mata Kuliah", "Nama Tugas", "Batas Waktu (Tenggat)", "Status Tenggat", "Link PDF", "URL Tugas", "Status Pengumpulan"])
        
        for course in courses:
            for assign in course.get("assignments", []):
                due = assign.get("due_date", "Tidak ada tenggat")
                
                # Klasifikasi Status Tenggat
                status = "Belum Terlewat"
                sub_status = assign.get("submission_status", "").lower()
                if "overdue" in sub_status or "terlambat" in sub_status:
                    status = "Terlewat"
                elif "submitted" in sub_status or "dikumpulkan" in sub_status:
                    status = "Sudah Dikumpulkan"
                elif "tidak ada tenggat" in due.lower() or due == "Tidak ada tenggat":
                    status = "Tidak Ada Tenggat"
                    
                writer.writerow([
                    course['name'],
                    course['id'],
                    assign.get('name', ''),
                    due,
                    status,
                    assign.get('pdf_links', ''),
                    assign.get('url', ''),
                    assign.get('submission_status', '')[:200]
                ])
    return filepath
