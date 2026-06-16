from typing import Dict, List
from collections import Counter as _Counter


class Counter:
    """Вычисление статистических показателей по результатам обнаружения.

    Все методы статические и не сохраняют состояние; класс инкапсулирует
    операции агрегации результатов, возвращаемых детектором.
    """

    @staticmethod
    def get_counts(results) -> Dict[str, int]:
        """Подсчёт количества обнаруженных объектов по классам."""
        counts: _Counter = _Counter()
        for result in results:
            for box in result.boxes:
                cls = int(box.cls[0])
                name = result.names[cls]
                counts[name] += 1
        return dict(counts)

    @staticmethod
    def get_confidences(results) -> Dict[str, List[float]]:
        """Сбор значений уверенности по каждому классу."""
        confidences: Dict[str, List[float]] = {}
        for result in results:
            for box in result.boxes:
                cls = int(box.cls[0])
                name = result.names[cls]
                confidences.setdefault(name, []).append(float(box.conf[0]))
        return confidences

    @staticmethod
    def get_summary(results) -> Dict[str, float]:
        """Сводная статистика: всего объектов, средняя уверенность."""
        confidences = Counter.get_confidences(results)
        total = sum(len(v) for v in confidences.values())
        all_conf = [c for v in confidences.values() for c in v]
        mean_conf = sum(all_conf) / len(all_conf) if all_conf else 0.0
        return {
            "total_objects": total,
            "mean_confidence": mean_conf,
            "unique_classes": len(confidences),
        }
