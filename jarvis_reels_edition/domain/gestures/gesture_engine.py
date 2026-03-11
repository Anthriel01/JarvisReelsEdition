from typing import List, Optional
from jarvis_reels_edition.core.interfaces.i_gesture_analyzer import IGestureAnalyzer
from jarvis_reels_edition.core.common.models import HandLandmarks, GestureEvent, GestureType, Point2D
from jarvis_reels_edition.domain.gestures.pinch_strategy import PinchStrategy
from jarvis_reels_edition.domain.gestures.swipe_strategy import SwipeStrategy
from jarvis_reels_edition.domain.gestures.finger_mode_strategy import FingerModeStrategy

class GestureEngine(IGestureAnalyzer):
    """
    Bütün matematiksel stratejileri bir araya getirerek, anlık gelen 
    HandLandmarks verisinden GestureEvent üretir.
    """
    
    def __init__(self):
        self.pinch_strategy = PinchStrategy()
        self.swipe_strategy = SwipeStrategy()
        self.finger_strategy = FingerModeStrategy()
        
        # Basit "Jitter" (Titreme) Koruması (Moving Average State)
        self.last_event: Optional[str] = None
        self.debounce_frames = 0
        self.COOLDOWN_FRAMES = 10  # Aynı hareketi üst üste spamlama süresi
        
    def analyze(self, landmarks_list: List[HandLandmarks], mode: str = "standard") -> Optional[GestureEvent]:
        # Birden fazla el varsa, varsayılan olarak en yüksek skorlu eli al
        if not landmarks_list:
            self.swipe_strategy.is_tracking = False
            return None
            
        primary_hand = landmarks_list[0]
        confidence = primary_hand.score
        
        if mode == "finger":
            self.finger_strategy.reset_anchor_if_needed() # Boşta kalma kontrolü
            event = self.finger_strategy.detect(primary_hand)
            return event

        # Standard Mode Logic (Mevcut)
        if self.debounce_frames > 0:
            self.debounce_frames -= 1
            self.swipe_strategy.detect(primary_hand)
            return None
            
        # 1. Öncelik: PINCH
        if self.pinch_strategy.detect(primary_hand):
            p_thumb = primary_hand.points[4]
            p_index = primary_hand.points[8]
            center_x = (p_thumb.x + p_index.x) / 2
            center_y = (p_thumb.y + p_index.y) / 2
            self.swipe_strategy.is_tracking = False
            self.debounce_frames = 3
            return GestureEvent(gesture_type=GestureType.PINCH, confidence=confidence, position=Point2D(center_x, center_y))

        # 2. Öncelik: SWIPE
        swipe_result = self.swipe_strategy.detect(primary_hand)
        if swipe_result:
            self.debounce_frames = self.COOLDOWN_FRAMES
            return GestureEvent(gesture_type=swipe_result, confidence=confidence)
            
        # 3. Öncelik: Mouse Move
        if len(primary_hand.points) >= 10:
            center_x, center_y = primary_hand.points[9].x, primary_hand.points[9].y
            return GestureEvent(gesture_type=GestureType.OPEN_HAND, confidence=confidence, position=Point2D(center_x, center_y))
            
        return None
