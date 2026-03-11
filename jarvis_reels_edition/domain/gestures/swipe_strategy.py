import time
from typing import Optional, Tuple
from jarvis_reels_edition.core.common.models import HandLandmarks, GestureType, Point2D
from jarvis_reels_edition.domain.gestures.math_utils import euclidean_distance_2d
from jarvis_reels_edition.domain.gestures.pinch_strategy import GestureConfig

class SwipeStrategy:
    """
    Kullanıcının elinin zaman içindeki (veya kareler arası) konum değişimini
    izleyerek Swipe (Kaydırma) hareketlerini analiz eder.
    """
    
    def __init__(self, threshold_x: float = GestureConfig.SWIPE_THRESHOLD_X, 
                 threshold_y: float = GestureConfig.SWIPE_THRESHOLD_Y,
                 time_window: float = GestureConfig.SWIPE_TIME_WINDOW):
        self.threshold_x = threshold_x
        self.threshold_y = threshold_y
        self.time_window = time_window
        
        # Olay takibi için state
        self.start_point: Optional[Point2D] = None
        self.start_time: float = 0.0
        self.is_tracking = False

    def detect(self, hand: HandLandmarks) -> Optional[str]:
        # Elin merkez noktası olarak bilek (0 numara) veya orta parmak kökü (9 numara) kullanılabilir.
        if len(hand.points) < 10:
            return None
            
        current_point = hand.points[9] # Orta parmak kökü
        current_time = time.time()
        
        # Açık bir el kullanıldığını varsayıyoruz. 
        # (Açık el kontrolü daha gelişmiş strateji sınıflarında eklenebilir)
        
        if not self.is_tracking:
            self.start_point = current_point
            self.start_time = current_time
            self.is_tracking = True
            return None
            
        # Eğer çok zaman geçtiyse, tracker'ı resetle
        if current_time - self.start_time > self.time_window:
            self.start_point = current_point
            self.start_time = current_time
            return None
            
        # Yeterli zaman penceresi içerisindeki hareket mesafesini hesapla
        dx = current_point.x - self.start_point.x
        dy = current_point.y - self.start_point.y
        
        # En büyük değişimin olduğu eksene göre swipe yönünü bul
        if abs(dx) > abs(dy):
            if abs(dx) > self.threshold_x:
                self.is_tracking = False # Swipe tamamlandı
                return GestureType.SWIPE_RIGHT if dx > 0 else GestureType.SWIPE_LEFT
        else:
            if abs(dy) > self.threshold_y:
                self.is_tracking = False # Swipe tamamlandı
                return GestureType.SWIPE_DOWN if dy > 0 else GestureType.SWIPE_UP
                
        return None
