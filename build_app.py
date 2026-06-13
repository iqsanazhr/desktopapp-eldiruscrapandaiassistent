import os
import subprocess
import shutil

def build():
    print("[*] Membersihkan build lama...")
    if os.path.exists("build"):
        shutil.rmtree("build")
    if os.path.exists("dist"):
        shutil.rmtree("dist")
        
    print("[*] Kompilasi React Frontend (Vite)...")
    subprocess.run(["npm", "run", "build"], cwd="frontend", shell=True, check=True)
    
    print("[*] Menjalankan PyInstaller...")
    # Add hidden imports if necessary
    cmd = [
        "python", "-m", "PyInstaller",
        "--noconsole",
        "--onedir",
        "--clean",
        "--icon", "eldiru.ico",
        "--add-data", f"frontend/dist{os.pathsep}frontend/dist",
        "--name", "EldiruKu",
        "main.py"
    ]
    subprocess.run(cmd, check=True)
    
    print("[+] Build selesai! Executable ada di dist/EldiruKu/EldiruKu.exe")

if __name__ == "__main__":
    build()
