from abc import ABC, abstractmethod
from typing import List
import numpy as np
from jarvis_reels_edition.core.common.models import HandLandmarks

class ITracker(ABC):
    """
    Görüntü üzerindeki eli (veya nesneyi) takip edip matematiksel 
    koordinatlarını (landmark) çıkartan sistemin arayüzü.
    """

    @abstractmethod
    def process_frame(self, frame_bgr: np.ndarray) -> List[HandLandmarks]:
        """
        Görüntü matrisini analiz ederek ekrandaki tüm ellerin nokta dizisini döndürür.
        
        Args:
            frame_bgr (np.ndarray): BGR formatında görüntü matrisi.
            
        Returns:
            List[HandLandmarks]: Tespit edilen eller.
        """
        pass

    @abstractmethod
    def release(self) -> None:
        """
        Takip motorunun bellekte ayırdığı kaynakları temizler (Örn: MediaPipe modeli).
        """
        pass
