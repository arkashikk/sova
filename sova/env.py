"""
Где запущен код: ноутбук, Colab или Kaggle — и куда там сохранять результаты.
"""

import os
from pathlib import Path


def detect_environment() -> str:
    """Возвращает "kaggle", "colab" или "local" (ваш компьютер)."""
    if "KAGGLE_KERNEL_RUN_TYPE" in os.environ:
        return "kaggle"
    if "COLAB_RELEASE_TAG" in os.environ or "COLAB_GPU" in os.environ:
        return "colab"
    return "local"


def runs_dir() -> Path:
    """Папка для результатов (графики, логи, чекпоинты) в текущей среде."""
    environment = detect_environment()
    if environment == "kaggle":
        # Всё, что лежит в /kaggle/working, сохраняется как результат запуска
        path = Path("/kaggle/working/runs")
    elif environment == "colab":
        # Диск Colab стирается вместе с сессией: нужное скачиваем или копируем на Диск
        path = Path("/content/runs")
    else:
        # Дома: папка runs/ в корне проекта (она в .gitignore)
        path = Path(__file__).resolve().parent.parent / "runs"
    path.mkdir(parents=True, exist_ok=True)
    return path