import sys
import os
import time
import psutil
import logging

# Proje kök dizinini PYTHONPATH'e ekleyelim ki importlar çalışsın
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from jarvis_reels_edition.infrastructure.camera.opencv_camera import OpenCVCamera
from jarvis_reels_edition.core.common.exceptions import CameraError

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)  # MB cinsinden

def test_camera_memory_leak():
    camera = OpenCVCamera(camera_index=0, width=1280, height=720, fps=30)
    
    try:
        camera.start()
        logging.info(f"Başlangıç Bellek Kullanımı: {get_memory_usage():.2f} MB")
        
        frames_read = 0
        start_time = time.time()
        
        mem_usages = []
        
        while frames_read < 100:  # 100 frame okuyup kapatacağız (Otomasyon için)
            success, frame = camera.read_frame()
            if not success:
                logging.error("Frame okunamadı!")
                break
                
            frames_read += 1
            
            if frames_read % 20 == 0:
                mem = get_memory_usage()
                mem_usages.append(mem)
                logging.info(f"Frame {frames_read} okundu. Bellek Kullanımı: {mem:.2f} MB")
                
            # Frame'i siliyoruz (Garbage Collection'ı teşvik)
            del frame
            
        elapsed_time = time.time() - start_time
        fps = frames_read / elapsed_time
        logging.info(f"Test tamamlandı. Ortalama FPS: {fps:.2f}")
        
        if len(mem_usages) >= 2:
            mem_diff = mem_usages[-1] - mem_usages[0]
            logging.info(f"Bellek Değişimi (İlk 20 ile Son 20 arası): {mem_diff:.2f} MB")
            if mem_diff > 10.0:
                logging.warning("Potansiyel Memory Leak tespit edildi!")
            else:
                logging.info("Bellek kullanımı stabil. Leak tespit edilmedi.")
                
    except CameraError as e:
        logging.error(f"Kamera Hatası: {e}")
    finally:
        camera.release()
        logging.info(f"Bitiş Bellek Kullanımı (Release Sonrası): {get_memory_usage():.2f} MB")

if __name__ == "__main__":
    test_camera_memory_leak()
