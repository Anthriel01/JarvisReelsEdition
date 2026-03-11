import sys
import os
import time
import cv2
import psutil
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from jarvis_reels_edition.infrastructure.camera.opencv_camera import OpenCVCamera
from jarvis_reels_edition.infrastructure.tracking.mediapipe_tracker import MediaPipeTracker

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def test_mediapipe_tracker_performance():
    camera = OpenCVCamera(camera_index=0, width=1280, height=720, fps=30)
    tracker = MediaPipeTracker(max_num_hands=1)
    
    try:
        camera.start()
        logging.info(f"Başlangıç Bellek Kullanımı: {get_memory_usage():.2f} MB")
        
        frames_to_test = 150
        frames_read = 0
        total_hands_detected = 0
        
        # Kamera ısınması için bir süre (opsiyonel)
        logging.info("Tracker Testi Başlıyor... Ellerinizi kameraya gösterebilirsiniz.")
        
        start_time = time.time()
        
        while frames_read < frames_to_test:
            success, frame = camera.read_frame()
            if not success:
                logging.error("Frame okunamadı!")
                break
                
            frames_read += 1
            
            # Tracker'ı çalıştır
            hands = tracker.process_frame(frame)
            if hands:
                total_hands_detected += 1
                if frames_read % 30 == 0:
                    logging.info(f"Tespit edilen el ({hands[0].handedness}) - Güven Skoru: {hands[0].score:.2f}")

            # Bellek sızıntısı olmaması için
            del frame
            
            if frames_read % 50 == 0:
                logging.info(f"Frame {frames_read}/{frames_to_test}. Bellek: {get_memory_usage():.2f} MB")

        elapsed_time = time.time() - start_time
        fps = frames_read / elapsed_time
        logging.info("-------------------------------------------------")
        logging.info(f"Test tamamlandı. İşlenen Frame: {frames_read}")
        logging.info(f"Ortalama İşleme Hızı (Tracker + Kamera FPS): {fps:.2f} FPS")
        logging.info(f"Toplam tespit edilen frame sayısı (Eller görünür): {total_hands_detected}")
        
    except Exception as e:
        logging.error(f"Hata oluştu: {e}")
    finally:
        tracker.release()
        camera.release()
        logging.info(f"Bitiş Bellek Kullanımı: {get_memory_usage():.2f} MB")

if __name__ == "__main__":
    test_mediapipe_tracker_performance()
