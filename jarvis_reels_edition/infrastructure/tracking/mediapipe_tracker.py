import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from typing import List
import logging
import os

from jarvis_reels_edition.core.interfaces.i_tracker import ITracker
from jarvis_reels_edition.core.common.models import HandLandmarks, Point3D

logger = logging.getLogger(__name__)

class MediaPipeTracker(ITracker):
    """
    ITracker arayüzünün Google MediaPipe (Tasks API) tabanlı implementasyonu.
    Görüntüleri işleyerek el landmark'larını (eklem koordinatlarını) çıkartır.
    """
    
    def __init__(self, 
                 max_num_hands: int = 1,
                 min_hand_detection_confidence: float = 0.5,
                 min_hand_presence_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """
        MediaPipe Hand Tracking başlatıcı (Python 3.12+ uyumlu Tasks API).
        """
        model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"MediaPipe model dosyası bulunamadı: {model_path}")
            
        base_options = python.BaseOptions(model_asset_path=model_path)
        
        # IMAGE modunda tek karelik işlem yapıyoruz:
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_hand_detection_confidence,
            min_hand_presence_confidence=min_hand_presence_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        logger.info(f"MediaPipe Tracker (Tasks API) başlatıldı. max_hands={max_num_hands}")

    def process_frame(self, frame_bgr: np.ndarray) -> List[HandLandmarks]:
        """
        BGR formatındaki görüntüyü alır, MediaPipe'ın beklediği mp.Image formatına çevirir
        ve tespit edilen ellerin koordinatlarını HandLandmarks nesneleri olarak döner.
        """
        if frame_bgr is None:
            return []

        # Bellek Sızıntısı (Memory Leak) Optimizasyonu
        frame_bgr.flags.writeable = False
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        
        # İşleme
        detection_result = self.detector.detect(mp_image)
        
        # Temizlik
        frame_bgr.flags.writeable = True
        del frame_rgb
        del mp_image
        
        detected_hands: List[HandLandmarks] = []
        
        if not detection_result.hand_landmarks:
            return detected_hands

        # Eğer el(ler) bulunduysa...
        for idx in range(len(detection_result.hand_landmarks)):
            hand_landmarks = detection_result.hand_landmarks[idx]
            handedness = detection_result.handedness[idx][0] # Category nesnesi
            
            handedness_label = handedness.category_name
            score = handedness.score
            
            # Landmark'ları (x, y, z) çevirme
            points = [Point3D(x=lm.x, y=lm.y, z=lm.z) for lm in hand_landmarks]
                
            hand_obj = HandLandmarks(
                points=points,
                handedness=handedness_label,
                score=score
            )
            detected_hands.append(hand_obj)
            
        return detected_hands

    def release(self) -> None:
        """
        MediaPipe modelinin bellekteki kalıntılarını temizler.
        """
        if self.detector is not None:
            self.detector.close()
            logger.info("MediaPipe Tracker belleği temizlendi ve kapatıldı.")
            self.detector = None
