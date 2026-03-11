from abc import ABC, abstractmethod
from typing import List, Optional
from jarvis_reels_edition.core.common.models import HandLandmarks, GestureEvent

class IGestureAnalyzer(ABC):
    """
    Takip motorundan gelen koordinat verilerini matematiksel olarak yorumlayıp,
    hangi hareketin (scroll, swipe, pinch vs.) yapıldığına karar veren arayüz.
    """

    @abstractmethod
    def analyze(self, landmarks_list: List[HandLandmarks]) -> Optional[GestureEvent]:
        """
        Ham koordinatları alır, geçmiş (history) datası veya anlık duruma göre
        yapılan hareketi (GestureType) hesaplar.
        """
        pass
