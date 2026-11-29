"""
Проверка окружения

Запуск из корня проекта: python -m sova.check_env
Скрипт только смотрит и печатает ответ, ничего не меняет в системе
"""

import platform
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from sova.env import detect_environment

# Требования
MIN_PYTHON = (3, 13)   # Версия Python
MIN_PYTHON_CLOUD = (3, 11)
MIN_FREE_GB = 100      # Место под корпуса, индексы и чекпоинты
# Корень проекта
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def report(ok: bool, text: str) -> bool:
    """Строка отчёта и результат проверки"""
    mark = "ОК" if ok else "НЕТ"
    print(f"[{mark}] {text}")
    return ok


def check_python() -> bool:
    minimum = MIN_PYTHON if detect_environment() == "local" else MIN_PYTHON_CLOUD
    ok = sys.version_info[:2] >= minimum
    need = ".".join(map(str, minimum))
    return report(ok, f"Python {platform.python_version()} (нужно {need} или новее)")


def check_venv() -> bool:
    in_venv = sys.prefix != sys.base_prefix
    in_project = Path(sys.prefix).resolve().is_relative_to(PROJECT_ROOT)
    ok = report(in_venv and in_project, f"Виртуальное окружение: {sys.prefix}")
    if not in_venv:
        print("      Запущен глобальный Python: окружение не активировано.")
    elif not in_project:
        print("      Окружение не из этого проекта: проверьте интерпретатор в PyCharm.")
    return ok


def check_utf8() -> bool:
    ok = bool(sys.flags.utf8_mode)
    return report(ok, f"Режим UTF-8 (PYTHONUTF8=1): {'включён' if ok else 'выключен'}")


def check_path() -> bool:
    # Кириллица и пробелы в пути ломают часть инструментов сборки.
    path = str(PROJECT_ROOT)
    ok = path.isascii() and " " not in path
    return report(ok, f"Путь к проекту без кириллицы и без пробелов: {path}")


def check_disk() -> bool:
    free_gb = shutil.disk_usage(PROJECT_ROOT).free / 1024**3
    ok = free_gb >= MIN_FREE_GB
    return report(ok, f"Свободно на диске проекта: {free_gb:.0f} ГБ (нужно {MIN_FREE_GB})")


def gpu_hint() -> str:
    """Что делать, если видеокарты не видно, — зависит от того, где мы запущены."""
    environment = detect_environment()
    if environment == "colab":
        return "включите GPU: Runtime → Change runtime type → T4 GPU"
    if environment == "kaggle":
        return "включите GPU: Session options → Accelerator → GPU T4 x2"
    return "установите или обновите драйвер NVIDIA (нужен 580+)"


def check_gpu_driver() -> bool:
    # Драйвер NVIDIA: без него видеокарта невидима для любых программ.
    exe = shutil.which("nvidia-smi")
    if exe is None:
        return report(False, f"nvidia-smi не найден: {gpu_hint()}")
    result = subprocess.run(
        [exe, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
        capture_output=True, text=True, timeout=30,
    )
    ok = result.returncode == 0
    info = (result.stdout if ok else result.stderr).strip()
    return report(ok, f"Видеокарта: {info}")


def check_git() -> bool:
    exe = shutil.which("git")
    if exe is None:
        return report(False, "git не найден: установите Git for Windows и откройте новый терминал")
    result = subprocess.run(
        [exe, "-C", str(PROJECT_ROOT), "branch", "--show-current"],
        capture_output=True, text=True, timeout=30,
    )
    ok = result.returncode == 0
    if ok:
        branch = result.stdout.strip() or "не выбрана"
        info = f"репозиторий, текущая ветка {branch}"
    else:
        info = "папка проекта не репозиторий: выполните git init"
    return report(ok, f"Git: {info}")


def check_torch_cuda() -> bool:
    try:
        import torch
    except ImportError:
        return report(False, "PyTorch не установлен: python -m pip install -r requirements-torch.txt")
    if torch.version.cuda is None:
        # Версия вида 2.15.0+cpu или 2.15.0 с PyPI — сборка без CUDA.
        return report(False, f"PyTorch {torch.__version__} собран без CUDA: переустановите из requirements-torch.txt")
    if not torch.cuda.is_available():
        return report(False, f"PyTorch {torch.__version__} не видит видеокарту: обновите драйвер NVIDIA (нужен 580+)")
    props = torch.cuda.get_device_properties(0)
    try:
        # Мини-вычисление на GPU: убеждаемся, что видеокарта не только видна, но и считает.
        x = torch.ones(1000, device="cuda")
        ok = (x * 2).sum().item() == 2000.0
    except RuntimeError as error:
        return report(False, f"Видеокарта видна, но не считает: {str(error).splitlines()[0]}")
    memory_gb = props.total_memory / 1024**3
    return report(
        ok,
        f"PyTorch {torch.__version__}: {props.name}, {memory_gb:.1f} ГБ, "
        f"compute capability {props.major}.{props.minor}",
    )


def show_packages(names: list[str]) -> None:
    print("Пакеты:")
    for name in names:
        try:
            version = metadata.version(name)
        except metadata.PackageNotFoundError:
            version = "не установлен"
        print(f"      {name}: {version}")


CLOUD_CHECKS = {"chech_python", "check_gpu_driver", "check_git", "check_torch_cuda"}


def main() -> int:
    environment = detect_environment()
    print(f"Проверка окружения СОВА · {platform.system()} {platform.release()} · среда: {environment}")
    checks = [check_python, check_venv, check_utf8, check_path,
              check_disk, check_gpu_driver, check_git, check_torch_cuda]
    if environment != "local":
        checks = [check for check in checks if check.__name__ in CLOUD_CHECKS]
    results = [check() for check in checks]
    show_packages(["pip", "requests", "pytest", "numpy", "torch", "sova"])
    passed = sum(results)
    print(f"Итог: {passed} из {len(results)} проверок пройдено.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())