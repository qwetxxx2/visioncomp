"""Модуль захвата видеопотока с веб-камеры в отдельном потоке."""

import cv2
from PyQt6.QtCore import QThread, pyqtSignal
from ultralytics import YOLO


class CameraThread(QThread):
    """Поток захвата и обработки кадров веб-камеры моделью YOLOv8.

    Сигнал frame_ready испускается с каждым обработанным кадром
    (в формате BGR-массива NumPy) для последующего отображения в GUI.
    """

    frame_ready = pyqtSignal(object)

    def __init__(self, detector, camera_index: int = 0, parent=None):
        super().__init__(parent)
        self.detector = detector
        self.camera_index = camera_index
        self._running = False

    def run(self) -> None:
        """Главный цикл потока: захват -> детекция -> эмиссия кадра."""
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            return
        self._running = True
        while self._running and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            # Инференс YOLOv8 и отрисовка рамок
            results = self.detector.model(frame)
            annotated = results[0].plot()
            self.frame_ready.emit(annotated)
        cap.release()

    def stop(self) -> None:
        """Корректная остановка потока."""
        self._running = False
        self.wait(2000)

