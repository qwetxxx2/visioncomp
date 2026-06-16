from ultralytics import YOLO
from typing import List, Dict, Any


class Detector:
    """Класс-обёртка над моделью YOLOv8 для обнаружения объектов.

    Инкапсулирует загрузку предобученной модели и предоставляет методы
    для инференса изображений и видеопотоков, а также преобразования
    результатов в формат, пригодный для сериализации экспортёром.
    """

    def __init__(self, model_path: str = "yolov8m.pt"):
        # При первом обращении веса загружаются из локального кэша
        # или скачиваются с официального репозитория Ultralytics.
        self.model = YOLO(model_path)

    def detect_image(self, image_path: str):
        """Обработка одного изображения. Возвращает объект Results."""
        return self.model(image_path)

    def detect_video(self, video_path: str, save: bool = True):
        """Покадровая обработка видеофайла с возможностью сохранения."""
        return self.model(video_path, save=save)

    @staticmethod
    def results_to_dict(results) -> List[Dict[str, Any]]:
        """Преобразование результатов обнаружения в список словарей.

        Возвращает список, каждый элемент которого содержит:
            class_id, class_name, confidence, bbox [x_min, y_min, x_max, y_max].
        Дальнейшая сериализация выполняется классом Exporter.
        """
        detections = []
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                detections.append({
                    "class_id": cls_id,
                    "class_name": result.names[cls_id],
                    "confidence": float(box.conf[0]),
                    "bbox": [float(v) for v in box.xyxy[0].tolist()],
                })
        return detections

