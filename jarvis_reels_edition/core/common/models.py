from dataclasses import dataclass
from typing import List

@dataclass
class Point2D:
    x: float
    y: float

@dataclass
class Point3D(Point2D):
    z: float

@dataclass
class HandLandmarks:
    """Tek bir elin tespit edilen referans noktalarını tutar."""
    points: List[Point3D]
    handedness: str  # "Left" veya "Right"
    score: float     # Tespit güven skoru (0.0 - 1.0)

class GestureType:
    SWIPE_UP = "SWIPE_UP"
    SWIPE_DOWN = "SWIPE_DOWN"
    SWIPE_LEFT = "SWIPE_LEFT"
    SWIPE_RIGHT = "SWIPE_RIGHT"
    PINCH = "PINCH"
    OPEN_HAND = "OPEN_HAND"
    FIST = "FIST"
    THUMBS_UP = "THUMBS_UP"
    UNKNOWN = "UNKNOWN"

@dataclass
class GestureEvent:
    """Bir jest algılandığında fırlatılacak olay modeli."""
    gesture_type: str
    confidence: float
    # İsteğe bağlı, örneğin pinch yapıldığındaki x,y noktası
    position: Point2D = None 
    metadata: dict = None     # Ekstra bilgi (ör. referans noktası, görsel veriler)
