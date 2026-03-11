from dataclasses import dataclass

@dataclass
class AppConfig:
    """Jarvis Reels Edition App Yapılandırması"""
    
    # Kamera Ayarları
    CAMERA_INDEX: int = 0
    CAMERA_WIDTH: int = 1280
    CAMERA_HEIGHT: int = 720
    CAMERA_FPS: int = 30
    
    # MediaPipe
    MAX_HANDS: int = 1
    
    # İşletim Sistemi & Ekran
    # OS Çözünürlüğünü PyAutoGUI'den okunacak (Dinamik)
    SMOOTHING_FACTOR: float = 0.25 # İmleç yumuşatma (0.1 Yavaş - 0.9 Hızlı)
    
    # Fare Etki Alanı - Deadzone (%)
    # Kameradaki çerçevenin sadece ortasındaki %X'lik kısmını tespit alanı sayarak, 
    # kolumuzu ekran dışına kadar uzatmamızı engeller. (Daha konforlu fare kullanımı)
    MOUSE_BOUNDING_BOX_MARGIN: float = 0.20
