import matplotlib.pyplot as plt
from matplotlib import rcParams

# Настройка шрифта для корректного отображения кириллицы
rcParams["font.family"] = "DejaVu Sans"


class Chart:
    """Построение диаграмм распределения обнаруженных объектов."""

    @staticmethod
    def create_chart(counts: dict, output_path: str = None) -> None:
        """Столбчатая диаграмма распределения обнаруженных объектов по классам.

        Аргументы:
            counts: словарь {название_класса: количество}
            output_path: путь для сохранения диаграммы (None — только показать)
        """
        if not counts:
            print("Нет данных для построения диаграммы")
            return

        names = list(counts.keys())
        values = list(counts.values())

        plt.figure(figsize=(12, 6))
        bars = plt.bar(names, values, color="#4C72B0", edgecolor="black")
        plt.title("Статистика обнаруженных объектов", fontsize=14)
        plt.xlabel("Класс объекта", fontsize=12)
        plt.ylabel("Количество", fontsize=12)
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()

        # Подписи значений над столбцами
        for bar, value in zip(bars, values):
            plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                     str(value), ha="center", va="bottom", fontsize=10)

        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches="tight")
            print(f"Диаграмма сохранена: {output_path}")
        else:
            plt.show()
        plt.close()

