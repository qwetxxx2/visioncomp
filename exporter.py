"""Модуль экспорта результатов обнаружения в форматы JSON и CSV.

Класс Exporter инкапсулирует логику сериализации: принимает список словарей
с описанием обнаруженных объектов (формат, возвращаемый методом
Detector.results_to_dict) и записывает его в файл JSON или CSV.
"""

import json
import csv
from typing import List, Dict, Any


class Exporter:
    """Сериализация результатов обнаружения объектов в файловые форматы.

    Все методы статические, что позволяет вызывать их без создания
    экземпляра класса: Exporter.to_json(detections, path).
    """

    @staticmethod
    def to_json(detections: List[Dict[str, Any]], output_path: str) -> None:
        """Экспорт списка обнаружений в JSON-файл.

        Структура записи:
            {
              "class_id": int,
              "class_name": str,
              "confidence": float,
              "bbox": [x_min, y_min, x_max, y_max]
            }
        """
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(detections, f, ensure_ascii=False, indent=2)

    @staticmethod
    def to_csv(detections: List[Dict[str, Any]], output_path: str) -> None:
        """Экспорт списка обнаружений в CSV-файл.

        Столбцы: class_id, class_name, confidence, x_min, y_min, x_max, y_max.
        """
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["class_id", "class_name", "confidence",
                 "x_min", "y_min", "x_max", "y_max"]
            )
            for det in detections:
                x_min, y_min, x_max, y_max = det["bbox"]
                writer.writerow([
                    det["class_id"], det["class_name"], det["confidence"],
                    x_min, y_min, x_max, y_max,
                ])
