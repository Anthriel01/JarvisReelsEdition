import sys
import os
import logging
import pyautogui

from jarvis_reels_edition.application.config import AppConfig
from jarvis_reels_edition.infrastructure.camera.opencv_camera import OpenCVCamera
from jarvis_reels_edition.infrastructure.tracking.mediapipe_tracker import MediaPipeTracker
from jarvis_reels_edition.domain.gestures.gesture_engine import GestureEngine
from jarvis_reels_edition.infrastructure.os_control.pyautogui_controller import PyAutoGUIController
from jarvis_reels_edition.application.app import AppController

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

def main():
    # 0. Arayüz ile Mod ve Kamera Seçimini Al
    from jarvis_reels_edition.application.ui import JarvisLauncher
    launcher = JarvisLauncher()
    selected_mode, selected_camera_index = launcher.get_selection()
    
    if not selected_mode:
        print("Seçim yapılmadı, çıkılıyor.")
        return

    config = AppConfig()
    config.CAMERA_INDEX = selected_camera_index # Seçilen kamerayı ayarla
    
    # OS Çözünürlüğünü al
    screen_w, screen_h = pyautogui.size()
    
    # 1. Dependency'leri (Bağımlılıkları) Oluştur
    camera = OpenCVCamera(
        camera_index=config.CAMERA_INDEX,
        width=config.CAMERA_WIDTH,
        height=config.CAMERA_HEIGHT,
        fps=config.CAMERA_FPS
    )
    
    tracker = MediaPipeTracker(max_num_hands=config.MAX_HANDS)
    
    gesture_engine = GestureEngine()
    
    os_controller = PyAutoGUIController(
        screen_width=screen_w, 
        screen_height=screen_h, 
        smoothing=config.SMOOTHING_FACTOR
    )
    
    from jarvis_reels_edition.application.visualizer import Visualizer
    visualizer = Visualizer()
    
    # 2. Ana Uygulamaya Enjekte Et
    app = AppController(
        config=config,
        camera=camera,
        tracker=tracker,
        gesture_engine=gesture_engine,
        os_controller=os_controller,
        visualizer=visualizer,
        mode=selected_mode
    )
    
    # 3. Çalıştır
    app.start()
    
    if visualizer:
        visualizer.close()

if __name__ == "__main__":
    main()
