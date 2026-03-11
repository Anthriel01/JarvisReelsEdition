import tkinter as tk
from tkinter import ttk
import cv2
import subprocess

class JarvisLauncher:
    """
    Uygulama başladığında gösterilecek sade seçim arayüzü.
    Kamera seçimi ve çalışma modu ayarlarını içerir.
    """
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Jarvis Reels Edition - Yapılandırma")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        self.selected_mode = None
        self.selected_camera = 0
        
        self.available_cameras = self._detect_cameras() # List of (index, name)
        
        self._setup_style()
        self._build_ui()
        
    def _detect_cameras(self):
        """Sistemdeki aktif kamera isimlerini ve indekslerini tespit eder."""
        import json
        try:
            # WMI sorgusunu JSON olarak al (FriendlyName, Name ve Caption'ı kontrol et)
            cmd = [
                'powershell', 
                '-Command', 
                "Get-CimInstance Win32_PnPEntity | Where-Object { $_.PNPClass -eq 'Camera' -or $_.Service -eq 'usbvideo' } | Select-Object FriendlyName, Name, Caption | ConvertTo-Json"
            ]
            output = subprocess.check_output(cmd).decode('utf-8', errors='ignore')
            if output.strip():
                data = json.loads(output)
                if isinstance(data, dict):
                    raw_names = [data.get('FriendlyName') or data.get('Name') or data.get('Caption')]
                elif isinstance(data, list):
                    raw_names = [d.get('FriendlyName') or d.get('Name') or d.get('Caption') for d in data]
                else:
                    raw_names = []
                # None olanları temizle ve sadece stringleri tut
                names = [str(n) for n in raw_names if n]
            else:
                names = []
        except:
            names = []

        index = 0
        arr = []
        # Maksimum 10 kamerayı tara (Bazı sanal kameralar yüksek indekslerde olabilir)
        while index < 8:
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
            if cap.isOpened():
                success, _ = cap.read()
                if success:
                    # Eğer isim listesi varsa eşleştirmeye çalış, yoksa generic isim ver
                    name = names[len(arr)] if len(arr) < len(names) else f"Kamera {index}"
                    arr.append((index, name))
                cap.release()
            index += 1
        return arr if arr else [(0, "Varsayılan Kamera")]

    def _setup_style(self):
        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 11), padding=8)
        style.configure("TLabel", font=("Helvetica", 11))
        style.configure("Header.TLabel", font=("Helvetica", 14, "bold"), foreground="#2c3e50")
        style.configure("TLabelframe.Label", font=("Helvetica", 10, "bold"))

    def _build_ui(self):
        # Başlık Bölümü
        header = ttk.Label(self.root, text="Jarvis Proje Yapılandırması", style="Header.TLabel")
        header.pack(pady=20)
        
        # Kamera Seçim Alanı
        cam_frame = ttk.LabelFrame(self.root, text=" Kamera Aygıtı (Aygıt Yöneticisi) ")
        cam_frame.pack(fill=tk.X, padx=50, pady=10)
        
        self.cam_labels = [f"[{idx}] {name}" for idx, name in self.available_cameras]
        self.cam_var = tk.StringVar(value=self.cam_labels[0])
        
        cam_dropdown = ttk.Combobox(cam_frame, textvariable=self.cam_var, state="readonly")
        cam_dropdown['values'] = self.cam_labels
        cam_dropdown.pack(pady=10, padx=20, fill=tk.X)
        
        # Bilgi Notu
        ttk.Label(self.root, text="Not: Telefon kamerasını seçmek için USB/Wi-Fi bağlayın.", 
                  font=("Helvetica", 8, "italic")).pack()

        # Mod Seçim Alanı
        mode_frame = ttk.LabelFrame(self.root, text=" Çalışma Modu ")
        mode_frame.pack(fill=tk.X, padx=50, pady=10)
        
        btn_standart = ttk.Button(mode_frame, text="Standart Mod (Mouse + Shortcuts)", 
                                  command=lambda: self._select("standard"))
        btn_standart.pack(pady=5, fill=tk.X, padx=20)
        
        btn_finger = ttk.Button(mode_frame, text="Parmak Modu (Reels Kaydırma)", 
                                command=lambda: self._select("finger"))
        btn_finger.pack(pady=5, fill=tk.X, padx=20)

    def _select(self, mode):
        # Seçilen etiketten indeksi ayıkla: "[0] Integrated Camera" -> 0
        try:
            label = self.cam_var.get()
            self.selected_camera = int(label.split("]")[0].replace("[", ""))
        except:
            self.selected_camera = 0
            
        self.selected_mode = mode
        self.root.destroy()

    def get_selection(self):
        self.root.mainloop()
        return self.selected_mode, self.selected_camera
