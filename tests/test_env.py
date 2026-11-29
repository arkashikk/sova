"""
Тесты определения среды: ноутбук, Colab или Kaggle.
"""

import pytest

from sova import env

CLOUD_VARIABLES = ["KAGGLE_KERNEL_RUN_TYPE", "COLAB_RELEASE_TAG", "COLAB_GPU"]


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in CLOUD_VARIABLES:
        monkeypatch.delenv(name, raising=False)


def test_local_by_default():
    assert env.detect_environment() == "local"


def test_kaggle_detected(monkeypatch):
    monkeypatch.setenv("KAGGLE_KERNEL_RUN_TYPE", "Interactive")
    assert env.detect_environment() == "kaggle"


@pytest.mark.parametrize("name", ["COLAB_RELEASE_TAG", "COLAB_GPU"])
def test_colab_detected(monkeypatch, name):
    monkeypatch.setenv(name, "1")
    assert env.detect_environment() == "colab"


def test_runs_dir_is_inside_project_when_local():
    path = env.runs_dir()
    assert path.name == "runs" and path.is_dir()
    assert (path.parent / "pyproject.toml").exists()  # runs/ лежит в корне проекта