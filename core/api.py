import os
import json
import webbrowser
from dotenv import load_dotenv, set_key
from core.scraper import fetch_all_data
from utils.file_manager import load_json, get_base_path
from core.ai_chat import EldiruAIChat

class Api:
    def get_courses(self):
        """Called by React to load courses from JSON"""
        courses = load_json()
        if not courses:
            return {"status": "empty", "data": []}
        return {"status": "ok", "data": courses}
        
    def sync_data(self):
        """Called by React to fetch new data from Moodle"""
        try:
            fetch_all_data()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def open_url(self, url):
        """Called by React to open URLs or files in the system's default browser"""
        try:
            webbrowser.open(url)
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def ai_chat(self, message):
        """Called by React to send message to Gemini AI"""
        try:
            if not hasattr(self, 'ai_agent'):
                self.ai_agent = EldiruAIChat()
            response = self.ai_agent.send_message(message)
            return {"status": "ok", "data": response}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_settings(self):
        """Called by React to get current environment settings"""
        try:
            env_path = os.path.join(get_base_path(), ".env")
            load_dotenv(dotenv_path=env_path, override=True)
            return {
                "status": "ok", 
                "data": {
                    "username": os.getenv("KORI_USERNAME", ""),
                    "password": os.getenv("KORI_PASSWORD", ""),
                    "gemini": os.getenv("Gemini", "")
                }
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def save_settings(self, data):
        """Called by React to save settings to .env"""
        try:
            env_path = os.path.join(get_base_path(), ".env")
            if not os.path.exists(env_path):
                open(env_path, 'a').close()
            
            if "username" in data: set_key(env_path, "KORI_USERNAME", data["username"])
            if "password" in data: set_key(env_path, "KORI_PASSWORD", data["password"])
            if "gemini" in data: set_key(env_path, "Gemini", data["gemini"])
            
            # Reload AI agent with new key
            if hasattr(self, 'ai_agent'):
                self.ai_agent.reload_api_key()
                
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def test_notification(self):
        """Called by React to test the notification system"""
        try:
            from core.notifier import check_h3_and_notify
            check_h3_and_notify()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
