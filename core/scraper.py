import os
import re
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from urllib.parse import urljoin
from utils.file_manager import download_pdf, save_to_json, save_to_csv
from datetime import datetime, timedelta

load_dotenv(override=True)

def parse_time_string(time_str):
    from datetime import timedelta
    years = days = hours = mins = secs = 0
    y_match = re.search(r'(\d+)\s*year', time_str)
    d_match = re.search(r'(\d+)\s*day', time_str)
    h_match = re.search(r'(\d+)\s*hour', time_str)
    m_match = re.search(r'(\d+)\s*min', time_str)
    s_match = re.search(r'(\d+)\s*sec', time_str)
    if y_match: years = int(y_match.group(1))
    if d_match: days = int(d_match.group(1))
    if h_match: hours = int(h_match.group(1))
    if m_match: mins = int(m_match.group(1))
    if s_match: secs = int(s_match.group(1))
    return timedelta(days=days + (years * 365), hours=hours, minutes=mins, seconds=secs)

BASE_URL = "https://eldiru.unsoed.ac.id"
CAS_LOGIN_URL = "https://kori.unsoed.ac.id/login"
SERVICE_URL = f"{BASE_URL}/login/index.php?authCAS=CAS"

def create_session():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    })
    return session

def cas_login(session, username, password):
    print("[*] Memulai proses login CAS...")
    params = {"service": SERVICE_URL}
    resp = session.get(CAS_LOGIN_URL, params=params)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    form = soup.find("form")

    hidden_fields = {}
    for inp in soup.find_all("input", {"type": "hidden"}):
        name = inp.get("name")
        value = inp.get("value", "")
        if name:
            hidden_fields[name] = value

    action = CAS_LOGIN_URL
    if form and form.get("action"):
        action = urljoin(CAS_LOGIN_URL, form["action"])

    payload = {
        **hidden_fields,
        "username": username,
        "password": password,
    }

    if "_eventId" not in payload:
        payload["_eventId"] = "submit"

    resp = session.post(action, data=payload, allow_redirects=True)

    if "Log out" in resp.text or "Logout" in resp.text or "/my/" in resp.url or "Dashboard" in resp.text:
        print("[+] Login BERHASIL!")
        return True

    if "Invalid" in resp.text or "credentials" in resp.text.lower():
        print("[-] Login GAGAL: Username atau password salah.")
        return False

    return True

def get_courses(session):
    print("\n[*] Mengambil daftar course (In Progress) menggunakan API...")
    resp = session.get(f"{BASE_URL}/my/")
    resp.raise_for_status()

    sesskey_match = re.search(r'"sesskey":"([^"]+)"', resp.text)
    if not sesskey_match:
        sesskey_match = re.search(r'sesskey=([^&"]+)', resp.text)
        
    if not sesskey_match:
        print("[-] Gagal menemukan sesskey.")
        return []

    sesskey = sesskey_match.group(1)
    
    ajax_url = f"{BASE_URL}/lib/ajax/service.php?sesskey={sesskey}&info=core_course_get_enrolled_courses_by_timeline_classification"
    ajax_payload = [{
        "index": 0,
        "methodname": "core_course_get_enrolled_courses_by_timeline_classification",
        "args": {
            "offset": 0,
            "limit": 99,
            "classification": "inprogress",
            "sort": "fullname"
        }
    }]
    
    try:
        resp_ajax = session.post(ajax_url, json=ajax_payload)
        resp_ajax.raise_for_status()
        data = resp_ajax.json()
        
        if data and not data[0].get("error"):
            raw_courses = data[0]["data"]["courses"]
            courses = []
            for c in raw_courses:
                courses.append({
                    "id": str(c["id"]),
                    "name": c["fullname"],
                    "url": f"{BASE_URL}/course/view.php?id={c['id']}"
                })
            return courses
        return []
    except Exception as e:
        print(f"[-] Gagal memanggil API: {e}")
        return []

def get_assignment_detail(session, assign_url):
    try:
        resp = session.get(assign_url)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        detail = {}

        heading = soup.find("h2") or soup.find("h1")
        if heading:
            detail["title"] = heading.get_text(strip=True)

        for row in soup.select("tr, .row, div"):
            text = row.get_text(" ", strip=True).lower()
            if "due date" in text or "tenggat" in text or "batas waktu" in text or "due:" in text:
                text_node = row.get_text(" ", strip=True)
                date_match = re.search(
                    r"(\d{1,2}\s+\w+\s+\d{4}[\s,]*\d{1,2}:\d{2}(?:\s*[APap][Mm])?)", text_node
                )
                if date_match:
                    detail["due_date"] = date_match.group(1)
                    break
                    
        # Check Activity Dates box
        activity_dates = soup.find("div", class_="activity-dates") or soup.find("div", class_=re.compile(r"box.*generalbox"))
        if activity_dates:
            dates_text = activity_dates.get_text(" ", strip=True)
            opened_match = re.search(r'Opened:\s*(.*?)(?:\s*Due:|$)', dates_text)
            due_match = re.search(r'Due:\s*(.*)', dates_text)
            if opened_match: detail['opened'] = opened_match.group(1).strip()
            if due_match: detail['due_date'] = due_match.group(1).strip()

        desc_div = soup.select_one(".intro, .activity-description, [role='main'] .box")
        if desc_div:
            desc_text = desc_div.get_text(" ", strip=True)
            if len(desc_text) > 1500:
                desc_text = desc_text[:1500] + "..."
            detail["description"] = desc_text

        status_table_el = soup.select_one(".submissionstatustable")
        if status_table_el:
            table_data = {}
            for tr in status_table_el.find_all("tr"):
                th = tr.find("th")
                td = tr.find("td")
                if th and td:
                    table_data[th.get_text(strip=True)] = td.get_text(" ", strip=True)
            detail['status_table'] = table_data
            
            # Fallback untuk Due date yang disembunyikan dalam tabel
            if "Due date" in table_data and "due_date" not in detail:
                detail["due_date"] = table_data["Due date"]
            
            # For backward compatibility
            sub_status = table_data.get("Submission status", "")
            time_rem = table_data.get("Time remaining", "")
            if "overdue" in time_rem.lower() or "terlambat" in time_rem.lower():
                sub_status += " overdue"
            detail["submission_status"] = sub_status
        else:
            status_area = soup.select_one(".gradingsummarytable")
            if status_area:
                detail["submission_status"] = status_area.get_text(" ", strip=True)[:300]

        submit_link = soup.find("a", href=re.compile(r"/mod/assign/view\.php.*action=editsubmission"))
        if submit_link:
            detail["can_submit"] = True
        else:
            detail["can_submit"] = False

        pdf_links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if ".pdf" in href.lower() or "pluginfile.php" in href.lower():
                if href not in pdf_links:
                    pdf_links.append(href)
        # --- KALKULASI TENGGAT WAKTU (REVERSE ENGINEERING DARI TIME REMAINING) ---
        if not detail.get("due_date"):
            time_rem = detail.get("status_table", {}).get("Time remaining", "").lower()
            last_mod_str = detail.get("status_table", {}).get("Last modified", "")
            
            calculated_date = None
            try:
                if "remaining" in time_rem:
                    delta = parse_time_string(time_rem)
                    calculated_date = datetime.now() + delta
                elif "overdue by" in time_rem:
                    delta = parse_time_string(time_rem)
                    calculated_date = datetime.now() - delta
                elif "submitted" in time_rem and "early" in time_rem and last_mod_str:
                    delta = parse_time_string(time_rem)
                    lm = datetime.strptime(last_mod_str.replace("  ", " "), "%A, %d %B %Y, %I:%M %p")
                    calculated_date = lm + delta
                elif "submitted" in time_rem and "late" in time_rem and last_mod_str:
                    delta = parse_time_string(time_rem)
                    lm = datetime.strptime(last_mod_str.replace("  ", " "), "%A, %d %B %Y, %I:%M %p")
                    calculated_date = lm - delta
            except Exception as e:
                pass
                
            if calculated_date:
                detail["due_date"] = calculated_date.strftime("%A, %d %B %Y, %I:%M %p")
            else:
                # --- ESTIMASI TENGGAT WAKTU (FALLBACK TERAKHIR) ---
                try:
                    if detail.get("opened"):
                        # Format Moodle: Tuesday, 12 May 2026, 1:00 PM
                        d = datetime.strptime(detail["opened"].replace("  ", " "), "%A, %d %B %Y, %I:%M %p")
                        estim = d + timedelta(days=7)
                    else:
                        estim = datetime.now() + timedelta(days=3)
                    detail["due_date"] = "[Estimasi] " + estim.strftime("%A, %d %B %Y, %I:%M %p")
                except Exception as e:
                    pass # Biarkan kosong jika format tidak dikenali

        return detail
    except Exception as e:
        print(f"    [!] Gagal mengambil detail: {e}")
        return {}

def get_assignments(session, course_id, course_url):
    resp = session.get(course_url)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    assignments = []

    assign_links = soup.select("a[href*='/mod/assign/view.php']")
    seen_ids = set()

    for link in assign_links:
        href = link.get("href", "")
        match = re.search(r"id=(\d+)", href)
        if not match:
            continue

        assign_id = match.group(1)
        if assign_id in seen_ids:
            continue
        seen_ids.add(assign_id)

        name = link.get_text(strip=True)
        if not name:
            continue

        full_url = urljoin(BASE_URL, href)
        assignments.append({
            "id": assign_id,
            "name": name,
            "url": full_url,
        })

    for assign in assignments:
        detail = get_assignment_detail(session, assign["url"])
        assign.update(detail)

    return assignments

def fetch_all_data():
    load_dotenv(override=True)
    username = os.getenv("KORI_USERNAME")
    password = os.getenv("KORI_PASSWORD")
    
    if not username or not password:
        print("[-] Error: KORI_USERNAME dan KORI_PASSWORD tidak ditemukan di .env")
        raise ValueError("Missing Credentials")

    session = create_session()
    if not cas_login(session, username, password):
        raise ValueError("Login Failed")

    courses = get_courses(session)
    if not courses:
        raise ValueError("No courses found or failed to fetch")

    for i, course in enumerate(courses, 1):
        print(f"[{i}/{len(courses)}] Mengambil tugas untuk {course['name']}...")
        course["assignments"] = get_assignments(session, course["id"], course["url"])

    print("\n[*] Menyimpan data ke JSON...")
    save_to_json(courses)

    print("\n[*] Mengunduh lampiran PDF...")
    for course in courses:
        for assign in course.get("assignments", []):
            if assign.get("pdf_links"):
                links = assign["pdf_links"].split("\n")
                for link in links:
                    link = link.strip()
                    if link:
                        if "introattachment" in link:
                            file_type = "Soal_Dari_Dosen"
                        elif "assignsubmission_file" in link:
                            file_type = "Tugas_Yang_Dikirim"
                        else:
                            file_type = "Lainnya"
                        download_pdf(session, link, course["name"], file_type)

    print("\n[*] Menyimpan data ke CSV...")
    save_to_csv(courses)
    print("[+] Sinkronisasi selesai!")
 