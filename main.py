import os
import sys
import webview
from core.api import Api

def get_base_path():
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

def main():
    api = Api()
    
    html_path = os.path.join(get_base_path(), "frontend", "dist", "index.html")
    
    # Dev mode uses Vite dev server, Prod uses compiled index.html
    dev_mode = not getattr(sys, 'frozen', False)
    
    if dev_mode and not os.path.exists(html_path):
        url = "http://localhost:5173"
    else:
        url = html_path
        
    # PyWebview configuration
    window = webview.create_window(
        'EldiruKu', 
        url=url, 
        js_api=api,
        width=1100, 
        height=800,
        background_color='#000000'
    )
    
    webview.start(debug=dev_mode)

if __name__ == "__main__":
    main()
