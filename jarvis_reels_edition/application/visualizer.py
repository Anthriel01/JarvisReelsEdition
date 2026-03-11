import cv2
import numpy as np
from typing import List
from jarvis_reels_edition.core.common.models import HandLandmarks, GestureEvent

class Visualizer:
    """
    Kamera görüntüsü üzerine el koordinatlarını ve algılanan jestleri 
    çizerek görsel geri bildirim sağlar (Jarvis UI efekti).
    """
    
    def __init__(self, window_name: str = "Jarvis Reels Edition - Debug View"):
        self.window_name = window_name
        # Pencereyi oluştur ve "Her Zaman Üstte" (Always on Top) yap
        cv2.namedWindow(self.window_name, cv2.WINDOW_AUTOSIZE)
        cv2.setWindowProperty(self.window_name, cv2.WND_PROP_TOPMOST, 1)

    # El eklem bağlantıları (Sıralı indexler)
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),      # Başparmak
        (0, 5), (5, 6), (6, 7), (7, 8),      # İşaret
        (9, 10), (10, 11), (11, 12),         # Orta (Bilekten değil 5-9-13-17 arası bağlantı)
        (13, 14), (14, 15), (15, 16),        # Yüzük
        (0, 17), (17, 18), (18, 19), (19, 20), # Serçe
        (5, 9), (9, 13), (13, 17)            # Avuç içi üstü
    ]

    def draw_debug(self, frame: np.ndarray, landmarks_list: List[HandLandmarks], event: GestureEvent = None) -> np.ndarray:
        """Görüntü üzerine çizim yapar."""
        h, w, _ = frame.shape
        
        # 0. Referans Çizgisi (Finger Mode için özel Kılavuz)
        if event and event.metadata and "anchor_y" in event.metadata:
            anchor_y = int(event.metadata["anchor_y"] * h)
            # Kesik çizgi veya şeffaf çizgi çekelim
            cv2.line(frame, (0, anchor_y), (w, anchor_y), (0, 255, 255), 1) # Sarı referans çizgisi
            cv2.putText(frame, "REFERANS (0 NOKTASI)", (10, anchor_y - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)

        for hand in landmarks_list:
            # 1. Bağlantıları (Skeleton) Çiz
            for connection in self.HAND_CONNECTIONS:
                p1_idx, p2_idx = connection
                pt1 = hand.points[p1_idx]
                pt2 = hand.points[p2_idx]
                
                pos1 = (int(pt1.x * w), int(pt1.y * h))
                pos2 = (int(pt2.x * w), int(pt2.y * h))
                cv2.line(frame, pos1, pos2, (255, 255, 255), 1) # Beyaz çizgiler

            # 2. Eklemleri (Joints) Çiz
            for pt in hand.points:
                px, py = int(pt.x * w), int(pt.y * h)
                cv2.circle(frame, (px, py), 3, (0, 255, 0), -1) # Yeşil noktalar
                
        # 3. Algılanan Jesti Ekrana Yaz
        if event:
            text = f"GESTURE: {event.gesture_type}"
            color = (0, 0, 255) if "SWIPE" in event.gesture_type else (255, 0, 0)
            cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            
            if event.position:
                px, py = int(event.position.x * w), int(event.position.y * h)
                cv2.drawMarker(frame, (px, py), (255, 255, 255), markerType=cv2.MARKER_CROSS, markerSize=20, thickness=2)

        return frame

    def show(self, frame: np.ndarray) -> bool:
        """Pencereyi gösterir. ESC tuşuna basılırsa False döner."""
        # Daha da küçük ve kompakt bir pencere
        small_frame = cv2.resize(frame, (480, 270))
        cv2.imshow(self.window_name, small_frame)
        
        if cv2.waitKey(1) & 0xFF == 27: # ESC
            return False
            
        # Pencere manuel kapatılırsa da yakalayalım
        if cv2.getWindowProperty(self.window_name, cv2.WND_PROP_VISIBLE) < 1:
            return False
            
        return True

    def close(self):
        cv2.destroyAllWindows()
