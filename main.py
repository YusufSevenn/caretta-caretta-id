import os
import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# --- AJAN SINIFLARI (AYNI MANTIK, TEMİZ YAPI) ---

class CarettaDataLoader:
    def __init__(self, db_path):
        self.db_path = db_path
        self.identities = {}

    def check_and_load(self):
        if not os.path.exists(self.db_path): return False
        folders = [f for f in os.listdir(self.db_path) if os.path.isdir(os.path.join(self.db_path, f))]
        for folder in folders:
            f_path = os.path.join(self.db_path, folder)
            images = [os.path.join(f_path, img) for img in os.listdir(f_path) if img.lower().endswith(('.png', '.jpg', '.jpeg'))]
            if images: self.identities[folder] = images
        return True

class PreprocessingAgent:
    def __init__(self):
        self.clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    def process(self, image_path):
        img = cv2.imread(image_path)
        if img is None: return None
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return self.clahe.apply(gray)

class DetectionAgent:
    def detect_and_crop(self, processed_img):
        edges = cv2.Canny(processed_img, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours: return cv2.resize(processed_img, (400, 400))
        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        return cv2.resize(processed_img[y:y+h, x:x+w], (400, 400))

class FeatureExtractionAgent:
    def __init__(self):
        self.orb = cv2.ORB_create(nfeatures=1500)
    def extract(self, img):
        return self.orb.detectAndCompute(img, None)

class IdentificationAgent:
    def __init__(self):
        self.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    def identify(self, target_des, memory):
        best_name, max_score = "Bilinmiyor", 0
        for name, des_list in memory.items():
            for db_des in des_list:
                matches = self.bf.match(target_des, db_des)
                if len(matches) > max_score:
                    max_score = len(matches)
                    best_name = name
        return best_name, max_score

# --- ARAYÜZ (GUI) KATMANI ---

class CarettaApp:
    def __init__(self, window):
        self.window = window
        self.window.title("CarettaID v2.0 - Biyometrik Tanıma")
        self.window.geometry("800x650")
        self.window.configure(bg="#f0f0f0")

        # Ajanları Başlat
        self.loader = CarettaDataLoader('assets/caretta_db')
        self.pre = PreprocessingAgent()
        self.det = DetectionAgent()
        self.feat = FeatureExtractionAgent()
        self.iden = IdentificationAgent()
        self.memory = {}

        self.setup_ui()
        self.load_database()

    def setup_ui(self):
        # Başlık
        tk.Label(self.window, text="Caretta Caretta Tanıma Sistemi", font=("Helvetica", 20, "bold"), bg="#f0f0f0", fg="#2c3e50").pack(pady=10)
        
        # Resim Gösterme Alanı
        self.canvas = tk.Label(self.window, text="Lütfen Fotoğraf Seçin", bg="white", width=50, height=20, relief="sunken")
        self.canvas.pack(pady=10)

        # Butonlar
        self.btn_select = tk.Button(self.window, text="Fotoğraf Yükle ve Tara", command=self.select_and_process, font=("Helvetica", 12), bg="#3498db", fg="white", padx=20, pady=10)
        self.btn_select.pack(pady=5)

        # Sonuç Paneli
        self.lbl_res = tk.Label(self.window, text="Durum: Bekleniyor...", font=("Helvetica", 14), bg="#f0f0f0")
        self.lbl_res.pack(pady=20)

    def load_database(self):
        if self.loader.check_and_load():
            for name, paths in self.loader.identities.items():
                self.memory[name] = []
                for p in paths:
                    img_p = self.pre.process(p)
                    img_c = self.det.detect_and_crop(img_p)
                    _, des = self.feat.extract(img_c)
                    if des is not None: self.memory[name].append(des)
            self.lbl_res.config(text="Sistem Hazır: Veri tabanı yüklendi.")
        else:
            messagebox.showerror("Hata", "Veri tabanı bulunamadı!")

    def select_and_process(self):
        path = filedialog.askopenfilename(filetypes=[("Görüntü Dosyaları", "*.jpg *.jpeg *.png")])
        if not path: return

        # Görüntü İşleme Hattı
        img_p = self.pre.process(path)
        img_c = self.det.detect_and_crop(img_p)
        kp, des = self.feat.extract(img_c)

        if des is not None:
            name, score = self.iden.identify(des, self.memory)
            self.lbl_res.config(text=f"Tahmin: {name} | Güven Skoru: {score}", fg="#27ae60")
            
            # Tkinter'da Resmi Göster
            res_view = cv2.drawKeypoints(img_c, kp, None, color=(0, 255, 0))
            res_view = cv2.cvtColor(res_view, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(res_view)
            img_tk = ImageTk.PhotoImage(image=img_pil)
            self.canvas.config(image=img_tk, text="")
            self.canvas.image = img_tk
        else:
            messagebox.showwarning("Uyarı", "Özellik çıkarılamadı!")

if __name__ == "__main__":
    root = tk.Tk()
    app = CarettaApp(root)
    root.mainloop()