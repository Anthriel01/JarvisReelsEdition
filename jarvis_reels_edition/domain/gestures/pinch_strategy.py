from jarvis_reels_edition.core.common.models import HandLandmarks, GestureType, GestureEvent
from jarvis_reels_edition.domain.gestures.math_utils import euclidean_distance_2d

class GestureConfig:
    """Jest hesaplamaları için eşik değerlerini belirler."""
    PINCH_THRESHOLD = 0.05       # Başparmak ve işaret parmağı arasındaki mesafe
    SWIPE_THRESHOLD_X = 0.15     # Minimum yatay kaydırma mesafesi oranı (ekranın %15'i)
    SWIPE_THRESHOLD_Y = 0.15     # Minimum dikey kaydırma mesafesi oranı
    SWIPE_TIME_WINDOW = 0.5      # Saniye cinsinden swipe kabul süresi

class PinchStrategy:
    """Pinch (Çimdik) hareketini, başparmak ve işaret parmağı ucu arasındaki mesafeyle hesaplar."""
    
    def __init__(self, threshold: float = GestureConfig.PINCH_THRESHOLD):
        self.threshold = threshold
        
    def detect(self, hand: HandLandmarks) -> bool:
        # MediaPipe landmark index: 4 (Başparmak ucu), 8 (İşaret parmağı ucu)
        if len(hand.points) < 9:
            return False
            
        thumb_tip = hand.points[4]
        index_tip = hand.points[8]
        
        distance = euclidean_distance_2d(thumb_tip, index_tip)
        return distance < self.threshold
