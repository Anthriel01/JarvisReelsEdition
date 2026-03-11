import pyautogui
import logging
from jarvis_reels_edition.core.interfaces.i_os_controller import IOSController

logger = logging.getLogger(__name__)

class PyAutoGUIController(IOSController):
    """
    IOSController arayüzünün PyAutoGUI kullanarak Windows/Linux/Mac üzerinde
    fare (Mouse) ve klavye (Keyboard) olaylarını işleyen implementasyonu.
    """
    
    def __init__(self, screen_width: int, screen_height: int, smoothing: float = 0.3):
        """
        Args:
            screen_width: Hedef ekranın piksel genişliği
            screen_height: Hedef ekranın piksel yüksekliği
            smoothing: Titremeyi (jitter) azaltmak için eski fare konumu ile yeni 
                       konum arasında interpolasyon katsayısı (0.0 - 1.0)
                       1.0 => Anında oraya zıpla (Sert), 0.1 => Yavaşça git (Yumuşak)
        """
        # PyAutoGUI güvenlik molasını (fail-safe) kapatıyoruz ki köşelere gidince hata atmasın,
        # Ancak yine de dikkatli kullanılmalıdır.
        pyautogui.FAILSAFE = False
        
        # Olaylar arasına otomatik gecikme koymasını kapatıyoruz ki gecikme (latency) düşsün.
        pyautogui.PAUSE = 0
        
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.smoothing = max(0.01, min(1.0, smoothing))
        
        # Jitter Smoothing State
        try:
            current_x, current_y = pyautogui.position()
            self.current_mx: float = current_x
            self.current_my: float = current_y
        except Exception:
            self.current_mx: float = screen_width / 2
            self.current_my: float = screen_height / 2

    def move_mouse(self, x_ratio: float, y_ratio: float, smooth: bool = True) -> None:
        """
        Ekranda fareyi kameradan gelen Oran (Ratio) (0.0 - 1.0) bazlı koordinatlara taşır.
        Burada bir Jitter (titreme) engelleyici smoothing (interpolasyon) kullanıyoruz.
        """
        # Hedef koordinatı gerçek piksel değerine çevir
        target_x = x_ratio * self.screen_width
        target_y = y_ratio * self.screen_height
        
        if smooth:
            # Low-pass filter mantığı: Yeni nokta ile eski nokta arasında yumuşak bir geçiş yap
            self.current_mx += (target_x - self.current_mx) * self.smoothing
            self.current_my += (target_y - self.current_my) * self.smoothing
        else:
            self.current_mx = target_x
            self.current_my = target_y
            
        # Ekranın dışına çıkmasını engelle (Boundary Check)
        final_x = max(0, min(self.screen_width - 1, int(self.current_mx)))
        final_y = max(0, min(self.screen_height - 1, int(self.current_my)))
        
        try:
            pyautogui.moveTo(final_x, final_y)
        except Exception as e:
            logger.debug(f"Fare hareket hatası: {e}")

    def scroll(self, amount: int) -> None:
        """
        Fare tekerleğini (scroll) oynatır.
        PyAutoGUI'de pozitif değer yukarı, negatif değer aşağı kaydırır.
        """
        try:
            pyautogui.scroll(amount)
        except Exception as e:
            logger.debug(f"Scroll hatası: {e}")

    def click(self, button: str = "left") -> None:
        """
        Fare tıklaması gönderir. Pinche (çimdik) tetiklenince çalışır.
        """
        try:
            pyautogui.click(button=button)
        except Exception as e:
            logger.debug(f"Click hatası: {e}")
            
    def swipe_action(self, direction: str) -> None:
        """
        Spesifik bir Swipe hareketi geldiğinde, Windows makrosu çalıştırır.
        Örnek Reels Kullanımı:
        SWIPE_UP -> Sayfayı Aşağı Kaydır (Sonraki Video) -> "pagedown" veya "down" ok tuşu
        SWIPE_DOWN -> Sayfayı Yukarı Kaydır (Önceki Video) -> "pageup"
        """
        try:
            if direction == "SWIPE_UP":
                # Elimizi yukarı kaldırmak = Ekranı aşağı ittirmek demek = pgdown tuşu
                pyautogui.press('pagedown')
                logger.info(">>> KLAVYE MAKROSU: PageDown (Sonraki Video)")
            elif direction == "SWIPE_DOWN":
                pyautogui.press('pageup')
                logger.info(">>> KLAVYE MAKROSU: PageUp (Önceki Video)")
            elif direction == "SWIPE_LEFT":
                # Web Browser geri gitme kısayolu (Alt + Sol ok)
                pyautogui.hotkey('browserback') # Direkt destekler
                logger.info(">>> KLAVYE MAKROSU: Geri (Browser Back)")
            elif direction == "SWIPE_RIGHT":
                pyautogui.hotkey('browserforward')
                logger.info(">>> KLAVYE MAKROSU: İleri (Browser Forward)")
        except Exception as e:
            logger.debug(f"Klavye Makro hatası: {e}")
