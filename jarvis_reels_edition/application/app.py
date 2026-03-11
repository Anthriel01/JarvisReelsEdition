import time
import logging

from jarvis_reels_edition.application.config import AppConfig
from jarvis_reels_edition.application.visualizer import Visualizer
from jarvis_reels_edition.core.interfaces.i_camera import ICamera
from jarvis_reels_edition.core.interfaces.i_tracker import ITracker
from jarvis_reels_edition.core.interfaces.i_gesture_analyzer import IGestureAnalyzer
from jarvis_reels_edition.core.interfaces.i_os_controller import IOSController
from jarvis_reels_edition.core.common.models import GestureType

logger = logging.getLogger(__name__)

class AppController:
    """
    Ana Orkestrasyon Sistemi. 
    Dependency Injection (DI) prensibi ile Kamera, Tracker, Analyzer ve Controller'ı birleştirir.
    While döngüsü içinde Event-Driven çalışır.
    """
    
    def __init__(self, 
                 config: AppConfig,
                 camera: ICamera, 
                 tracker: ITracker, 
                 gesture_engine: IGestureAnalyzer, 
                 os_controller: IOSController,
                 visualizer: Visualizer = None,
                 mode: str = "standard"):
        self.config = config
        self.camera = camera
        self.tracker = tracker
        self.engine = gesture_engine
        self.os_controller = os_controller
        self.visualizer = visualizer
        self.mode = mode
        self.is_running = False

    def start(self) -> None:
        """Sistemi başlatır ve Ana I/O Döngüsüne (Main Loop) girer."""
        try:
            self.camera.start()
            self.is_running = True
            logger.info("Jarvis: Sistem Çevrimiçi. OS Kontrolü devrede. Kapatmak için terminalde Ctrl+C yapınız.")
            
            self._main_loop()
        except KeyboardInterrupt:
            logger.info("Kullanıcı tarafından kapatıldı (Ctrl+C).")
        except Exception as e:
            logger.error(f"Sistem Çöktü: {e}")
        finally:
            self.shutdown()

    def _main_loop(self) -> None:
        """Gerçek zamanlı kamera frame okuma ve olay tetikleme döngüsü."""
        while self.is_running:
            success, frame = self.camera.read_frame()
            if not success:
                logger.warning("Frame okunamadı, atlanıyor...")
                time.sleep(0.01)
                continue
                
            # 1. El algılama (Tracking)
            hands = self.tracker.process_frame(frame)
            
            if not hands:
                del frame
                continue
                
            # 2. Jest Analizi (Seçilen Moda Göre)
            gesture_event = self.engine.analyze(hands, mode=self.mode)
            
            # 3. Görsellestirme (Opsiyonel)
            if self.visualizer:
                debug_frame = self.visualizer.draw_debug(frame.copy(), hands, gesture_event)
                # ESC tuşuna basılırsa veya pencere kapatılırsa False döner
                if not self.visualizer.show(debug_frame):
                    self.is_running = False
            
            # 4. İşletim Sistemi Aksiyonları (Controller Mapping)
            if gesture_event:
                self._dispatch_event(gesture_event)
                
            # Frame referansını bellekten sil
            del frame
                
    def _dispatch_event(self, event) -> None:
        """Tespit edilen matematiksel olayı (GestureEvent) OS komutuna çevirir."""
        
        # 3.A Fareyi Hareket Ettir (Mouse Move) - Her halükarda OPEN_HAND veya PINCH esnasında fare hareket eder.
        if event.position:
            # position.x ve position.y kameradan 0.0 ile 1.0 aralığında gelir.
            # Bounding Box uygulayarak kenarlardaki boşlukları keselim (Daha az kol hareketi = daha konforlu).
            margin = self.config.MOUSE_BOUNDING_BOX_MARGIN
            
            # Formül:  (x - margin) / (1.0 - 2*margin)
            raw_x = (event.position.x - margin) / (1.0 - 2 * margin)
            raw_y = (event.position.y - margin) / (1.0 - 2 * margin)
            
            # Sınırlara oturt (Clamp)
            clamped_x = max(0.0, min(1.0, raw_x))
            clamped_y = max(0.0, min(1.0, raw_y))
            
            self.os_controller.move_mouse(clamped_x, clamped_y, smooth=True)
            
        # 3.B Fareye Tıkla (Left Click)
        if event.gesture_type in [GestureType.PINCH, GestureType.THUMBS_UP]:
            self.os_controller.click("left")
            logger.info(f"OS EVENT: Tıklama İşlemi Başarılı ({event.gesture_type})")
            
        # 3.C Reels/Shorts Swipe Action (Makro/Key Press)
        elif event.gesture_type in [GestureType.SWIPE_UP, GestureType.SWIPE_DOWN, GestureType.SWIPE_LEFT, GestureType.SWIPE_RIGHT]:
            self.os_controller.swipe_action(event.gesture_type)
            # Ufak bir zaman boşluğu tanıyın ki bir browser sayfası kayarken kasmasın
            time.sleep(0.3) 

    def shutdown(self) -> None:
        """Bağımlılıkların belleklerini serbest bırakarak güvenli kapatma sağlar."""
        self.is_running = False
        logger.info("Jarvis çevrimdışı oluyor... Kaynaklar serbest bırakılıyor.")
        if hasattr(self.tracker, 'release'):
            self.tracker.release()
        if hasattr(self.camera, 'release'):
            self.camera.release()
