import os
from PIL import Image
import win32com.client

def create_icon(image_path, icon_path):
    img = Image.open(image_path)
    # Resize to common icon sizes
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    img.save(icon_path, sizes=icon_sizes)
    print(f"Icon saved to {icon_path}")

def create_shortcut(target_path, shortcut_path, icon_path):
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.TargetPath = target_path
    shortcut.WorkingDirectory = os.path.dirname(target_path)
    shortcut.IconLocation = icon_path
    shortcut.save()
    print(f"Shortcut created at {shortcut_path}")

if __name__ == "__main__":
    base_dir = r"c:\proyectos_python\MisApps\scrapping"
    img_path = r"C:\Users\educa\.gemini\antigravity\brain\b96698b5-7b5f-4dbf-a598-d53c561d3c7e\scraper_pro_icon_base_1767787654649.png"
    icon_path = os.path.join(base_dir, "app_icon.ico")
    bat_path = os.path.join(base_dir, "start.bat")
    
    # Use 'Escritorio' or 'Desktop' - we'll try to find the actual path
    desktop = os.path.join(os.environ["USERPROFILE"], "Desktop")
    if not os.path.exists(desktop):
        # Fallback to Spanish 'Escritorio'
        desktop = os.path.join(os.environ["USERPROFILE"], "Escritorio")
    
    shortcut_path = os.path.join(desktop, "Scraper Pro.lnk")

    create_icon(img_path, icon_path)
    create_shortcut(bat_path, shortcut_path, icon_path)
