# VisionComp — Система распознавания объектов на изображениях и видео

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-6.x-green?logo=qt&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-11B533?logo=ultralytics&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-red?logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

> Настольное приложение для обнаружения объектов на статичных изображениях, видеофайлах и потоке веб-камеры с использованием нейросетевой модели **YOLOv8**. Графический интерфейс построен на PyQt6, инференс выполняется через `ultralytics`, результаты детекции можно выгружать в форматы JSON и CSV.

---

## Содержание

- [Возможности](#возможности)
- [Архитектура](#архитектура)
- [Требования](#требования)
- [Установка](#установка)
- [Запуск](#запуск)
- [Использование графического интерфейса](#использование-графического-интерфейса)
- [Использование как библиотеки](#использование-как-библиотеки)
- [Структура проекта](#структура-проекта)
- [Конфигурация](#конфигурация)
- [Форматы выходных данных](#форматы-выходных-данных)
- [Решение проблем](#решение-проблем)
- [Часто задаваемые вопросы](#часто-задаваемые-вопросы)
- [Лицензия](#лицензия)

---

## Возможности

- **Распознавание на изображениях** — выбор файлов форматов PNG, JPG, JPEG, BMP; отрисовка bounding-боксов с подписями классов и значениями уверенности.
- **Обработка видеофайлов** — покадровый инференс для MP4, AVI, MOV, MKV с возможностью сохранения размеченного видео.
- **Поток веб-камеры в реальном времени** — отдельный `QThread` (`CameraThread`) захватывает кадры и выполняет детекцию без блокировки главного окна.
- **Регулируемый порог уверенности** — настройка `conf` от 0.0 до 1.0 с шагом 0.05 через `QDoubleSpinBox`.
- **Статистика по классам** — модуль `Counter` подсчитывает количество объектов каждого класса, среднюю уверенность и число уникальных классов.
- **Локализация на русский язык** — словарь `translations` переводит все 80 классов датасета COCO (person, car, dog и т.д.) на русский.
- **Экспорт результатов** — сериализация списка обнаружений в `JSON` (структурированный формат) и `CSV` (таблица с координатами боксов) через класс `Exporter`.
- **Диаграммы распределения** — модуль `Chart` на базе Matplotlib строит столбчатую диаграмму количества объектов по классам.
- **80 классов объектов COCO** — поддержка стандартного набора классов предобученной модели YOLOv8.

---

## Архитектура

Проект построен по модульной архитектуре с разделением ответственности. Каждый модуль отвечает за одну функциональную область и может использоваться независимо.

```
┌──────────────────────────────────────────────────────────────┐
│                     gui.py  (MainWindow)                     │
│                  PyQt6 — точка входа в GUI                   │
└──────┬────────────────┬───────────────┬───────────────┬──────┘
       │                │               │               │
       ▼                ▼               ▼               ▼
┌─────────────┐  ┌─────────────┐  ┌────────────┐  ┌────────────┐
│  detector   │  │   stats     │  │  exporter  │  │   camera   │
│   .py       │  │   .py       │  │   .py      │  │   .py      │
│             │  │             │  │            │  │            │
│ Detector    │  │ Counter     │  │ Exporter   │  │CameraThread│
│  detect_*   │  │  get_counts │  │  to_json   │  │  QThread   │
│  to_dict    │  │  get_summary│  │  to_csv    │  │  frame_sig │
└──────┬──────┘  └─────────────┘  └────────────┘  └────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│         ultralytics.YOLO             │
│   предобученная модель yolov8m.pt    │
└──────────────────────────────────────┘

┌─────────────┐         ┌─────────────────┐
│  chart.py   │         │  translator.py  │
│  Chart      │         │  translations   │
│  matplotlib │         │  80 классов COCO│
└─────────────┘         └─────────────────┘
```

### Назначение модулей

| Модуль            | Класс / Объект    | Назначение                                                          |
|-------------------|-------------------|---------------------------------------------------------------------|
| `detector.py`     | `Detector`        | Обёртка над YOLOv8: загрузка модели, инференс, конвертация в dict  |
| `gui.py`          | `MainWindow`      | Главное окно PyQt6, координация всех модулей, точка входа `main()` |
| `stats.py`        | `Counter`         | Статические методы агрегации результатов: счётчики, средние         |
| `exporter.py`     | `Exporter`        | Сериализация обнаружений в JSON и CSV                               |
| `camera.py`       | `CameraThread`    | Поток захвата веб-камеры на `QThread`, эмиссия кадров через сигнал |
| `chart.py`        | `Chart`           | Построение столбчатой диаграммы через Matplotlib                    |
| `translator.py`   | `translations`    | Словарь перевода классов COCO → русский                             |

### Принципы проектирования

- **Единая ответственность (SRP)** — каждый класс отвечает за одну задачу: `Detector` только за инференс, `Exporter` только за сериализацию, `Counter` только за статистику.
- **DRY (Don't Repeat Yourself)** — логика экспорта вынесена в `Exporter` и вызывается из `MainWindow`, дублирование исключено.
- **Статические методы без состояния** — `Counter`, `Exporter` и `Chart` используют `@staticmethod`, что упрощает тестирование и использование без создания экземпляра.
- **Многопоточность GUI** — захват камеры вынесен в `QThread`, чтобы блокирующий `cv2.VideoCapture.read()` не завис интерфейс.

---

## Требования

### Системные требования

- **Операционная система**: Windows 10/11, Linux (Ubuntu 20.04+, Fedora 35+), macOS 11+
- **Python**: 3.10 или новее (рекомендуется 3.11/3.12)
- **ОЗУ**: минимум 8 ГБ (для модели `yolov8m.pt`), рекомендуется 16 ГБ
- **GPU** (опционально): CUDA-совместимая видеокарта ускоряет инференс в 3–10 раз; без GPU работает на CPU
- **Дисковое пространство**: ~500 МБ (веса моделей + зависимости)
- **Веб-камера**: любая USB или встроенная (для режима реального времени)

### Зависимости Python

| Пакет           | Версия   | Назначение                              |
|-----------------|----------|-----------------------------------------|
| `ultralytics`   | >=8.1.0  | Инференс YOLOv8, загрузка весов         |
| `PyQt6`         | >=6.5.0  | Графический интерфейс                   |
| `opencv-python` | >=4.8.0  | Чтение изображений/видео, захват камеры |
| `matplotlib`    | >=3.7.0  | Построение диаграмм распределения       |
| `torch`         | >=2.0.0  | Бэкенд PyTorch (зависимость ultralytics)|
| `numpy`         | >=1.24.0 | Работа с массивами кадров               |

---

## Установка

### Шаг 1. Клонирование репозитория

```bash
git clone https://github.com/<ваш-username>/visioncomp.git
cd visioncomp
```

### Шаг 2. Создание виртуального окружения

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> Если PowerShell блокирует запуск скрипта, выполните:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Шаг 3. Установка зависимостей

Создайте файл `requirements.txt` со следующим содержимым:

```txt
ultralytics>=8.1.0
PyQt6>=6.5.0
opencv-python>=4.8.0
matplotlib>=3.7.0
numpy>=1.24.0
```

Установите зависимости:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Шаг 4. (Опционально) Установка CUDA-сборки PyTorch

Для работы на GPU установите сборку PyTorch с поддержкой CUDA (пример для CUDA 12.1):

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

Проверить доступность GPU можно командой:

```bash
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

### Шаг 5. Автоматическая загрузка весов модели

При первом запуске приложения (или первом вызове `Detector()`) файл весов `yolov8m.pt` будет автоматически скачан с официального репозитория Ultralytics и помещён в рабочую директорию. Размер — около 52 МБ.

Если вам нужна другая модель (nano, small, large, xlarge), измените аргумент по умолчанию в `detector.py`:

```python
self.model = YOLO(model_path)  # по умолчанию "yolov8m.pt"
```

Доступные варианты: `yolov8n.pt`, `yolov8s.pt`, `yolov8m.pt`, `yolov8l.pt`, `yolov8x.pt`.

---

## Запуск

### Запуск графического интерфейса

Из корневой директории проекта выполните:

```bash
python gui.py
```

После запуска откроется окно «Система распознавания объектов YOLOv8» размером 1280×720 пикселей с панелью кнопок сверху, областью предпросмотра по центру и панелью статистики справа.

### Запуск из произвольной директории

Если вы находитесь не в папке проекта, используйте полный путь:

```bash
python /path/to/visioncomp/gui.py
```

### Создание ярлыка / .desktop-файла (Linux)

Для удобства запуска можно создать `.desktop`-файл:

```ini
[Desktop Entry]
Name=VisionComp
Comment=Распознавание объектов YOLOv8
Exec=/path/to/venv/bin/python /path/to/visioncomp/gui.py
Icon=/path/to/visioncomp/icon.png
Terminal=false
Type=Application
Categories=Graphics;Science;
```

Сохранив его в `~/.local/share/applications/visioncomp.desktop`, вы получите пункт в меню приложений.

### Проверка установки

Чтобы убедиться, что все зависимости установлены корректно, выполните:

```bash
python -c "from ultralytics import YOLO; from PyQt6.QtWidgets import QApplication; import cv2; import matplotlib; print('OK')"
```

Если вывод `OK` — всё готово к работе.

---

## Использование графического интерфейса

### Обработка изображения

1. Нажмите кнопку **«Открыть изображение»**.
2. В диалоге выбора файла укажите PNG, JPG, JPEG или BMP.
3. Изображение отобразится в области предпросмотра, а справа появится статистика по обнаруженным классам.
4. При необходимости отрегулируйте **«Порог уверенности»** перед открытием файла (по умолчанию 0.25).

### Обработка видеофайла

1. Нажмите **«Открыть видео»**.
2. Выберите файл MP4, AVI, MOV или MKV.
3. После завершения покадровой обработки в директории `runs/detect/` появится размеченное видео.
4. Статистика справа обновится суммарно по всем кадрам.

### Режим веб-камеры

1. Нажмите **«Веб-камера»** — кнопка поменяет надпись на **«Остановить камеру»**.
2. В области предпросмотра начнётся потоковая обработка кадров с инференсом YOLOv8 в реальном времени.
3. Для остановки нажмите **«Остановить камеру»** — поток корректно завершится через `QThread.wait()`.

### Экспорт результатов

После выполнения обнаружения (на изображении или видео) результаты можно выгрузить:

- **«Экспорт в JSON»** — откроется диалог сохранения; будет создан файл `results.json` со структурой:
  ```json
  [
    {
      "class_id": 0,
      "class_name": "person",
      "confidence": 0.8723,
      "bbox": [120.5, 45.1, 310.8, 420.6]
    }
  ]
  ```
- **«Экспорт в CSV»** — будет создан файл `results.csv` с колонками `class_id, class_name, confidence, x_min, y_min, x_max, y_max`.

Если попытаться экспортировать без выполненного обнаружения, появится предупреждение **«Сначала выполните обнаружение»**.

---

## Использование как библиотеки

Модули `Detector`, `Counter`, `Exporter`, `Chart` можно использовать в собственных скриптах без GUI.

### Пример 1. Обработка одного изображения и экспорт в JSON

```python
from detector import Detector
from exporter import Exporter

# При первом запуске скачается yolov8m.pt (~52 МБ)
detector = Detector(model_path="yolov8m.pt")
results = detector.detect_image("test.jpg")

detections = Detector.results_to_dict(results)
Exporter.to_json(detections, "output.json")
print(f"Обнаружено объектов: {len(detections)}")
```

### Пример 2. Получение статистики и построение диаграммы

```python
from detector import Detector
from stats import Counter
from chart import Chart

detector = Detector()
results = detector.detect_image("street.jpg")

# Количество объектов по классам
counts = Counter.get_counts(results)
print(counts)
# {'person': 5, 'car': 3, 'traffic light': 2}

# Сводная статистика
summary = Counter.get_summary(results)
print(summary)
# {'total_objects': 10, 'mean_confidence': 0.842, 'unique_classes': 3}

# Построение диаграммы (сохранение в PNG)
Chart.create_chart(counts, output_path="chart.png")
```

### Пример 3. Обработка видео и экспорт в CSV

```python
from detector import Detector
from exporter import Exporter

detector = Detector()
results = detector.detect_video("input.mp4", save=True)

detections = Detector.results_to_dict(results)
Exporter.to_csv(detections, "video_detections.csv")
```

### Пример 4. Интеграция в собственный цикл чтения кадров

```python
import cv2
from detector import Detector
from translator import translations

detector = Detector()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    results = detector.model(frame)
    annotated = results[0].plot()
    cv2.imshow("Detection", annotated)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

---

## Структура проекта

```
visioncomp/
├── gui.py             # Главное окно PyQt6, точка входа main()
├── detector.py        # Класс Detector — обёртка над YOLOv8
├── stats.py           # Класс Counter — агрегация результатов
├── exporter.py        # Класс Exporter — экспорт в JSON/CSV
├── camera.py          # Класс CameraThread — поток веб-камеры
├── chart.py           # Класс Chart — диаграммы Matplotlib
├── translator.py      # Словарь translations — перевод классов COCO
├── requirements.txt   # Зависимости Python
├── README.md          # Этот файл
└── runs/              # (создаётся при запуске) результаты YOLO
    └── detect/
        └── train/     # Размеченные видео и изображения
```

---

## Конфигурация

### Параметры по умолчанию

| Параметр                  | Расположение            | Значение по умолчанию | Описание                            |
|---------------------------|-------------------------|-----------------------|-------------------------------------|
| Модель YOLOv8             | `detector.py:13`        | `yolov8m.pt`          | Архитектура m (средняя)             |
| Размер окна               | `gui.py:29`             | 1280×720              | Размер главного окна при запуске    |
| Порог уверенности         | `gui.py:49`             | 0.25                  | Минимальная уверенность для бокса   |
| Индекс камеры             | `camera.py:17`          | 0                     | Индекс устройства веб-камеры        |
| Цвет столбцов диаграммы   | `chart.py:27`           | `#4C72B0`             | Цвет графика Matplotlib             |
| Шрифт диаграммы           | `chart.py:5`            | `DejaVu Sans`         | Поддержка кириллицы                 |

### Смена модели

Чтобы использовать более лёгкую (быструю) или более тяжёлую (точную) модель, отредактируйте `detector.py`:

```python
def __init__(self, model_path: str = "yolov8n.pt"):  # nano — самый быстрый
    self.model = YOLO(model_path)
```

Сравнение моделей YOLOv8 (на датасете COCO val2017):

| Модель       | Размер | mAP@0.5:0.95 | Скорость (CPU)  | Скорость (GPU)  |
|--------------|--------|--------------|-----------------|-----------------|
| `yolov8n.pt` | 6 МБ   | 0.373        | ~80 мс/кадр     | ~2 мс/кадр      |
| `yolov8s.pt` | 22 МБ  | 0.447        | ~130 мс/кадр    | ~3 мс/кадр      |
| `yolov8m.pt` | 52 МБ  | 0.502        | ~250 мс/кадр    | ~5 мс/кадр      |
| `yolov8l.pt` | 87 МБ  | 0.529        | ~400 мс/кадр    | ~7 мс/кадр      |
| `yolov8x.pt` | 131 МБ | 0.540        | ~600 мс/кадр    | ~10 мс/кадр     |

### Смена индекса камеры

Если в системе несколько камер, измените аргумент в `gui.py:111`:

```python
self.camera_thread = CameraThread(self.detector, camera_index=1)
```

---

## Форматы выходных данных

### JSON (`results.json`)

Массив объектов с полями:

| Поле          | Тип    | Описание                                            |
|---------------|--------|-----------------------------------------------------|
| `class_id`    | int    | Идентификатор класса COCO (0–79)                    |
| `class_name`  | string | Англоязычное название класса (например, `person`)   |
| `confidence`  | float  | Уверенность модели в диапазоне [0.0, 1.0]           |
| `bbox`        | array  | Координаты рамки `[x_min, y_min, x_max, y_max]` в пикселях |

### CSV (`results.csv`)

Таблица с заголовком и одной строкой на каждое обнаружение:

```csv
class_id,class_name,confidence,x_min,y_min,x_max,y_max
0,person,0.8723,120.5,45.1,310.8,420.6
2,car,0.9145,50.0,200.3,290.4,400.1
```

---

## Решение проблем

### 1. `ModuleNotFoundError: No module named 'ultralytics'`

**Причина:** не активировано виртуальное окружение или не установлены зависимости.

**Решение:**
```bash
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows
pip install -r requirements.txt
```

### 2. `OSError: libGL.so.1: cannot open shared object file`

**Причина:** в Linux отсутствует системная библиотека OpenGL (нужна OpenCV).

**Решение (Ubuntu/Debian):**
```bash
sudo apt install libgl1-mesa-glx libglib2.0-0
```

**Альтернатива:** использовать headless-сборку OpenCV:
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

### 3. Веб-камера не открывается / чёрный экран

**Возможные причины и решения:**
- Камера занята другим приложением (Zoom, Skype) — закройте его.
- Неверный индекс камеры — попробуйте `camera_index=1` в `gui.py:111`.
- В Linux нет прав на `/dev/video*`:
  ```bash
  sudo usermod -a -G video $USER
  # затем перелогиньтесь
  ```

### 4. Медленный инференс на CPU

**Решения:**
- Переключитесь на более лёгкую модель `yolov8n.pt` (см. [Смену модели](#смена-модели)).
- Установите CUDA-сборку PyTorch (см. [Шаг 4](#шаг-4-опционально-установка-cuda-сборки-pytorch)).
- Уменьшите разрешение входного кадра: `results = self.model(frame, imgsz=416)`.

### 5. `QThread: Destroyed while thread is still running`

**Причина:** окно закрыто во время работы камеры без вызова `stop()`.

**Решение:** перед закрытием окна всегда нажимайте **«Остановить камеру»**. Для автоматической остановки можно добавить в `MainWindow.__init__` обработчик `closeEvent`:

```python
def closeEvent(self, event):
    if self.camera_thread is not None:
        self.camera_thread.stop()
    event.accept()
```

### 6. Кириллица в диаграмме отображается квадратами

**Решение:** в `chart.py` шрифт `DejaVu Sans` поддерживает кириллицу, но если у вас нестандартная сборка Matplotlib, замените его на `SimHei` или `Arial Unicode MS`:

```python
rcParams["font.family"] = "SimHei"
```

### 7. `FileNotFoundError: yolov8m.pt`

**Решение:** приложение пытается загрузить модель из интернета при первом запуске. Если доступ к `github.com` заблокирован, скачайте веса вручную с [официальной страницы Ultralytics](https://github.com/ultralytics/assets/releases) и поместите файл `yolov8m.pt` в корень проекта.

---

## Часто задаваемые вопросы

**В1. Можно ли использовать собственную обученную модель YOLOv8?**

Да. Передайте путь к вашему файлу `.pt` в конструктор:
```python
detector = Detector(model_path="my_custom_model.pt")
```
Убедитесь, что классы в вашей модели совпадают с ключами словаря `translations` в `translator.py`, иначе русские названия не подставятся.

**В2. Сколько оперативной памяти требует приложение?**

При использовании `yolov8m.pt` — около 1–2 ГБ ОЗУ во время инференса. Для `yolov8x.pt` — до 4 ГБ. В режиме веб-камеры добавляется буфер кадров OpenCV (~200 МБ).

**В3. Работает ли приложение на компьютерах без GPU?**

Да. PyTorch и Ultralytics автоматически используют CPU. Скорость инференса будет в 5–10 раз ниже, чем на GPU, но функциональность полностью сохраняется.

**В4. Как добавить новый класс для перевода?**

Откройте `translator.py` и добавьте запись в словарь `translations`:
```python
"new_class": "Новый класс",
```
Ключ должен совпадать с названием класса в вашей модели YOLOv8.

**В5. Можно ли пакетно обработать папку изображений?**

В текущей версии GUI такой функции нет, но через API библиотеки это делается просто:
```python
import glob
from detector import Detector
from exporter import Exporter

detector = Detector()
all_detections = []
for img_path in glob.glob("images/*.jpg"):
    results = detector.detect_image(img_path)
    all_detections.extend(Detector.results_to_dict(results))

Exporter.to_json(all_detections, "batch_results.json")
```

**В6. Поддерживаются ли RTSP/HTTP видеопотоки с IP-камер?**

Модуль `CameraThread` использует `cv2.VideoCapture`, который поддерживает RTSP. Можно расширить класс, передавая URL потока вместо индекса камеры:
```python
cap = cv2.VideoCapture("rtsp://user:pass@192.168.1.10:554/stream")
```

**В7. Как включить сохранение размеченного видео?**

В `gui.py:106` параметр `save=True` уже передаётся в `detect_video`. Файл сохраняется в `runs/detect/train/`. Чтобы изменить путь, передайте аргумент `project` и `name`:
```python
self.detector.model(video_path, save=True, project="output", name="annotated")
```

---

## Лицензия

Проект распространяется под лицензией **MIT**. Подробнее см. файл `LICENSE`.

Используемые библиотеки имеют собственные лицензии:
- **ultralytics** — AGPL-3.0 (для коммерческого использования требуется Enterprise License от Ultralytics)
- **PyQt6** — GPL/Commercial (для проприетарных приложений нужна коммерческая лицензия)
- **OpenCV** — Apache 2.0
- **Matplotlib** — PSF-based (совместима с MIT)

Перед коммерческим использованием убедитесь, что лицензии зависимостей соответствуют вашему сценарию распространения.

---

## Благодарности

- [Ultralytics](https://github.com/ultralytics/ultralytics) — за модель YOLOv8 и Python-библиотеку
- [PyQt Project](https://www.riverbankcomputing.com/software/pyqt/) — за фреймворк PyQt6
- [OpenCV](https://opencv.org/) — за библиотеку компьютерного зрения
- Датасет [COCO](https://cocodataset.org/) — за аннотированные изображения для предобучения модели
