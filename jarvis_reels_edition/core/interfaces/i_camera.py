from abc import ABC, abstractmethod
from typing import Tuple, Optional
import numpy as np

class ICamera(ABC):
    """
    Kamera donanımından görüntü almak için kullanılacak evrensel arayüz.
    OpenCV veya başka bir kütüphane implementasyonu için base class.
    """

    @abstractmethod
    def start(self) -> None:
        """Kamera donanımını başlatır ve kullanıma hazır hale getirir."""
        pass

    @abstractmethod
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Kameradan tek bir frame okur.
        Returns:
            Tuple[bool, np.ndarray]: (Başarılı mı?, Görüntü Matrisi)
        """
        pass

    @abstractmethod
    def release(self) -> None:
        """
        Kamera donanımını güvenli bir şekilde kapatır (Graceful Shutdown)
        ve belleği (RAM/VRAM) temizler.
        """
        pass
