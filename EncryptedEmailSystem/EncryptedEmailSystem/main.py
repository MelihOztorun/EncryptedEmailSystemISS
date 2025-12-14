import tkinter as tk
from pages.login_page import LoginPage
from utils.database import setup_database

def main():
    # 1. Veritabanını hazırla
    setup_database()

    # 2. Ana pencereyi oluştur
    root = tk.Tk()
    
    # 3. Giriş sayfasını başlat
    LoginPage(root)
    
    # 4. Döngüyü başlat
    root.mainloop()

if __name__ == "__main__":
    main()