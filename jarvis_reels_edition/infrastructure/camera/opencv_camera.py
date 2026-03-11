import cv2
import numpy as np
from typing import Tuple, Optional
import logging

from jarvis_reels_edition.core.interfaces.i_camera import ICamera
from jarvis_reels_edition.core.common.exceptions import CameraNotFoundError, CameraReadError

logger = logging.getLogger(__name__)

class OpenCVCamera(ICamera):
    """
    ICamera arayüzünün cv2.VideoCapture tabanlı implementasyonu.
    Bağlı donanımları kontrol eder ve GC (Garbage Collection) odaklı yönetir.
    """
    def __init__(self, camera_index: int = 0, width: int = 1280, height: int = 720, fps: int = 30):
        self._camera_index = camera_index
        self._width = width
        self._height = height
        self._fps = fps
        self._cap: Optional[cv2.VideoCapture] = None

    def start(self) -> None:
        if self._cap is not None and self._cap.isOpened():
            logger.warning("Kamera zaten açık.")
            return

        # DirectShow (DSHOW) arka ucu (backend) Windows tabanlı cihazlarda 
        # açılış hızını arttırır ve spesifik çözünürlük kilitlenmelerini engeller.
        self._cap = cv2.VideoCapture(self._camera_index, cv2.CAP_DSHOW)
        
        if not self._cap.isOpened():
            # Fallback (standart yakalama)
            self._cap = cv2.VideoCapture(self._camera_index)
            if not self._cap.isOpened():
                raise CameraNotFoundError(f"Kamera (index: {self._camera_index}) bulunamadı veya başlatılamadı.")

        # Çözünürlük ve FPS ayarları
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
        self._cap.set(cv2.CAP_PROP_FPS, self._fps)
        
        logger.info(f"Kamera (index: {self._camera_index}) başarıyla başlatıldı: {self._width}x{self._height} @ {self._fps}FPS")

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        if self._cap is None or not self._cap.isOpened():
            return False, None

        ret, frame = self._cap.read()
        
        if not ret or frame is None:
            return False, None
            
        # Ön kamerada (webcam) el hareketleri ayna (mirror) etkisinde olduğu için
        # kullanıcının sağı ve solu karışmaması adına görüntüyü Y ekseninde (flip(1)) çeviriyoruz.
        frame = cv2.flip(frame, 1)
        
        return True, frame

    def release(self) -> None:
        """Kamera kaynağını serbest bırakır. Bellek sızıntısını önler."""
        if self._cap is not None and self._cap.isOpened():
            self._cap.release()
            logger.info("Kamera serbest bırakıldı ve bellek temizlendi.")
        self._cap = None
        # İstemci seviyesindeki gösterim pencereleri cv2.destroyAllWindows() 
        # App/Client seviyesinde çağrılacaktır, burada sadece donanım erişimini kesiyoruz.
