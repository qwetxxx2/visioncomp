import sys
from translator import translations
from exporter import Exporter
from camera import CameraThread
from detector import Detector
from stats import Counter
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel,
    QFileDialog, QTextEdit, QVBoxLayout, QHBoxLayout,
    QMessageBox, QDoubleSpinBox
)
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt
import cv2


class MainWindow(QWidget):
    """Главное окно графического интерфейса системы распознавания.

    Координирует работу модулей Detector, Counter, Exporter и CameraThread,
    обеспечивая пользователю доступ к функциям обнаружения объектов на
    изображениях, видеофайлах и потоке веб-камеры, а также экспорту
    результатов в форматы JSON и CSV.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Система распознавания объектов YOLOv8")
        self.resize(1280, 720)

        # Состояние приложения
        self.detector = Detector()
        self.current_results = None
        self.camera_thread = None

        # Элементы интерфейса
        self.image_label = QLabel("Выберите изображение или видео для анализа")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_image = QPushButton("Открыть изображение")
        self.btn_video = QPushButton("Открыть видео")
        self.btn_camera = QPushButton("Веб-камера")
        self.btn_export_json = QPushButton("Экспорт в JSON")
        self.btn_export_csv = QPushButton("Экспорт в CSV")

        self.conf_spin = QDoubleSpinBox()
        self.conf_spin.setRange(0.0, 1.0)
        self.conf_spin.setSingleStep(0.05)
        self.conf_spin.setValue(0.25)

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumWidth(300)

        # Сигналы
        self.btn_image.clicked.connect(self.open_image)
        self.btn_video.clicked.connect(self.open_video)
        self.btn_camera.clicked.connect(self.toggle_camera)
        self.btn_export_json.clicked.connect(self.export_json)
        self.btn_export_csv.clicked.connect(self.export_csv)

        # Компоновка
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.btn_image)
        btn_layout.addWidget(self.btn_video)
        btn_layout.addWidget(self.btn_camera)
        btn_layout.addWidget(QLabel("Порог уверенности:"))
        btn_layout.addWidget(self.conf_spin)

        export_layout = QHBoxLayout()
        export_layout.addWidget(self.btn_export_json)
        export_layout.addWidget(self.btn_export_csv)

        main_layout = QVBoxLayout()
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(self.image_label, stretch=1)
        main_layout.addLayout(export_layout)

        side_layout = QVBoxLayout()
        side_layout.addWidget(QLabel("Статистика:"))
        side_layout.addWidget(self.stats_text)

        h_layout = QHBoxLayout()
        h_layout.addLayout(main_layout, stretch=3)
        h_layout.addLayout(side_layout, stretch=1)
        self.setLayout(h_layout)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выбрать изображение",
            "", "Изображения (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        self.current_results = self.detector.detect_image(path)
        self._display_image(path)
        self._update_stats()

    def open_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выбрать видео",
            "", "Видео (*.mp4 *.avi *.mov *.mkv)"
        )
        if not path:
            return
        self.current_results = self.detector.detect_video(path, save=True)
        self._update_stats()

    def toggle_camera(self):
        if self.camera_thread is None:
            self.camera_thread = CameraThread(self.detector)
            self.camera_thread.frame_ready.connect(self._display_cv_frame)
            self.camera_thread.start()
            self.btn_camera.setText("Остановить камеру")
        else:
            self.camera_thread.stop()
            self.camera_thread = None
            self.btn_camera.setText("Веб-камера")

    def _display_image(self, path):
        pixmap = QPixmap(path)
        self.image_label.setPixmap(
            pixmap.scaled(self.image_label.size(),
                          Qt.AspectRatioMode.KeepAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
        )

    def _display_cv_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
        self.image_label.setPixmap(
            QPixmap.fromImage(qimg).scaled(
                self.image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def _update_stats(self):
        if self.current_results is None:
            return
        counts = Counter.get_counts(self.current_results)
        lines = [f"{translations.get(k, k)}: {v}" for k, v in counts.items()]
        self.stats_text.setPlainText("\n".join(lines))

    def export_json(self):
        if self.current_results is None:
            QMessageBox.warning(self, "Экспорт", "Сначала выполните обнаружение.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить JSON", "results.json", "JSON (*.json)"
        )
        if path:
            detections = self.detector.results_to_dict(self.current_results)
            Exporter.to_json(detections, path)
            QMessageBox.information(self, "Экспорт", f"Сохранено: {path}")

    def export_csv(self):
        if self.current_results is None:
            QMessageBox.warning(self, "Экспорт", "Сначала выполните обнаружение.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить CSV", "results.csv", "CSV (*.csv)"
        )
        if path:
            detections = self.detector.results_to_dict(self.current_results)
            Exporter.to_csv(detections, path)
            QMessageBox.information(self, "Экспорт", f"Сохранено: {path}")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
