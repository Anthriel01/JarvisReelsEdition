import sys
import os
import time
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from jarvis_reels_edition.infrastructure.camera.opencv_camera import OpenCVCamera
from jarvis_reels_edition.infrastructure.tracking.mediapipe_tracker import MediaPipeTracker
from jarvis_reels_edition.domain.gestures.gesture_engine import GestureEngine
from jarvis_reels_edition.core.common.models import GestureType

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def test_gesture_math():
    camera = OpenCVCamera(camera_index=0, width=1280, height=720, fps=30)
    tracker = MediaPipeTracker(max_num_hands=1)
    engine = GestureEngine()
    
    try:
        camera.start()
        logging.info("Gesture Analiz Testi Başladı. Lütfen Kameraya Elinizi Gösterip Hareketler Yapın...")
        logging.info("Test 10 saniye sürecek.")
        
        frames_read = 0
        start_time = time.time()
        test_duration = 30 # saniye testi arttırıyoruz okuma payı vs.
        
        while time.time() - start_time < test_duration:
            success, frame = camera.read_frame()
            if not success:
                logging.error("Frame okunamadı!")
                break
                
            frames_read += 1
            
            hands = tracker.process_frame(frame)
            if hands:
                event = engine.analyze(hands)
                if event:
                    if event.gesture_type in [GestureType.SWIPE_UP, GestureType.SWIPE_DOWN, GestureType.SWIPE_LEFT, GestureType.SWIPE_RIGHT, GestureType.PINCH]:
                        logging.info(f">>> JEST ALGILANDI: {event.gesture_type} | Güven: {event.confidence:.2f}")

            # Temizlik
            del frame
            
        logging.info(f"Test tamamlandı. İşlenen Frame: {frames_read}")
        
    except Exception as e:
        logging.error(f"Hata oluştu: {e}")
    finally:
        tracker.release()
        camera.release()

if __name__ == "__main__":
    test_gesture_math()
