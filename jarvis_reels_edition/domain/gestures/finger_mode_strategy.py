import time
from typing import Optional
from jarvis_reels_edition.core.common.models import HandLandmarks, GestureType, Point2D, GestureEvent

class FingerModeConfig:
    """Parmak modu için özel eşik değerleri."""
    VERTICAL_THRESHOLD = 0.14  # Kullanıcı isteği: Daha hassas (0.18 -> 0.14)
    DEBOUNCE_TIME = 0.4        # Ardışık tetiklemeleri önlemek için

class FingerModeStrategy:
    """
    Parmak Modu (En Sade Hal):
    - YUKARI hareket: Swipe Down (PageUp - Önceki Video)
    - AŞAĞI hareket: Swipe Up (PageDown - Sonraki Video)
    - TIKLAMA YOK.
    """
    
    def __init__(self, threshold: float = FingerModeConfig.VERTICAL_THRESHOLD):
        self.threshold = threshold
        self.anchor_y: Optional[float] = None
        self.last_triggered_time: float = 0.0

    def detect(self, hand: HandLandmarks) -> Optional[GestureEvent]:
        # Sadece işaret parmağı ucu (8) yeterli
        if len(hand.points) < 9:
            return None
            
        current_time = time.time()
        index_tip = hand.points[8]
        
        # 1. Referans Noktası (Anchor) Sabitleme
        if self.anchor_y is None:
            self.anchor_y = index_tip.y
            
        # 2. Hareket Bazlı Kontrol (Sadece Kaydırma)
        dy = index_tip.y - self.anchor_y
        
        # Debounce kontrolü
        if current_time - self.last_triggered_time < FingerModeConfig.DEBOUNCE_TIME:
            return GestureEvent(
                gesture_type=GestureType.UNKNOWN,
                confidence=hand.score,
                metadata={"anchor_y": self.anchor_y}
            )
            
        # Eğer hareket dikeyde threshold'u geçerse
        if abs(dy) > self.threshold:
            self.last_triggered_time = current_time
            
            # Yukarı hareket (Y azalır) -> PageUp (SWIPE_DOWN)
            # Aşağı hareket (Y artar) -> PageDown (SWIPE_UP)
            event_type = GestureType.SWIPE_DOWN if dy < 0 else GestureType.SWIPE_UP
            
            return GestureEvent(
                gesture_type=event_type,
                confidence=hand.score,
                metadata={"anchor_y": self.anchor_y}
            )
            
        return GestureEvent(
            gesture_type=GestureType.UNKNOWN,
            confidence=hand.score,
            metadata={"anchor_y": self.anchor_y}
        )

    def reset_anchor_if_needed(self):
        """Kullanıcı isteğiyle sabitlendi."""
        pass
