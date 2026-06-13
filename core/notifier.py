import threading
import time
import schedule
import subprocess
from datetime import datetime
from utils.file_manager import load_json

def show_toast(title, message):
    # Escape quotes
    title = title.replace("'", "''").replace('"', '""')
    message = message.replace("'", "''").replace('"', '""')
    ps_script = f"""
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.UI.Notifications.ToastNotification, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
    $APP_ID = 'EldiruKu'
    $template = @"
    <toast>
        <visual>
            <binding template="ToastText02">
                <text id="1">{title}</text>
                <text id="2">{message}</text>
            </binding>
        </visual>
    </toast>
"@
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml($template)
    $toast = New-Object Windows.UI.Notifications.ToastNotification $xml
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($APP_ID).Show($toast)
    """
    try:
        subprocess.Popen(["powershell", "-WindowStyle", "Hidden", "-Command", ps_script], 
                         creationflags=subprocess.CREATE_NO_WINDOW)
    except Exception as e:
        print("Gagal menampilkan notifikasi:", e)

def check_h3_and_notify():
    courses = load_json()
    if not courses:
        return
        
    h3_tasks = []
    for course in courses:
        for assign in course.get("assignments", []):
            sub_status = assign.get("submission_status", "").lower()
            if "submitted" in sub_status or "dikumpulkan" in sub_status:
                continue
            due = assign.get("due_date", "Tidak ada tenggat")
            if due != "Tidak ada tenggat":
                try:
                    # due_date is like: "Friday, 24 April 2026, 5:00 PM" or "[Estimasi] Tuesday, 12 May 2026, 1:00 PM"
                    clean_due = due.replace("[Estimasi] ", "").strip()
                    # Parse using the correct format including weekday
                    due_dt = datetime.strptime(clean_due, "%A, %d %B %Y, %I:%M %p")
                    diff = (due_dt - datetime.now()).days
                    if 0 <= diff <= 3:
                        h3_tasks.append(assign.get("name"))
                except Exception as e:
                    pass
                    
    if h3_tasks:
        msg = f"Ada {len(h3_tasks)} tugas H-3 yang belum dikerjakan!\n" + "\n".join(h3_tasks[:3])
        if len(h3_tasks) > 3: msg += "\ndan lainnya..."
        show_toast("EldiruKu - Peringatan", msg)
    else:
        show_toast("EldiruKu - Peringatan", "Yeay! Tidak ada tugas mendesak (H-3).")

def start_scheduler():
    def run_schedule():
        schedule.every().day.at("08:00").do(check_h3_and_notify)
        schedule.every().day.at("12:00").do(check_h3_and_notify)
        schedule.every().day.at("15:00").do(check_h3_and_notify)
        schedule.every().day.at("18:00").do(check_h3_and_notify)
        schedule.every().day.at("20:00").do(check_h3_and_notify)
        
        while True:
            schedule.run_pending()
            time.sleep(60)
            
    threading.Thread(target=run_schedule, daemon=True).start()
