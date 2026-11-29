"""
Тесты замера скорости: формула TFLOPS и работа time.matmul.
"""

import math

import pytest

torch = pytest.importorskip("torch")

from sova.bench_matmul import (
    available_cases,
    matmul_tflops,
    tflops_curve,
    time_matmul,
)


def test_tflops_known_value():
    assert matmul_tflops(1000, 1.0) == pytest.approx(0.002)


@pytest.mark.parametrize("n, seconds", [(0, 1.0), (-5, 1.0), (100, 0.0)])
def test_tflops_rejects_bad_input(n, seconds):
    with pytest.raises(ValueError):
        matmul_tflops(n, seconds)


def test_time_matmul_small_on_cpu():
    seconds = time_matmul("cpu", torch.float32, n=64, repeats=2)
    assert 0 < seconds < 1


def test_available_cases_start_with_cpu():
    assert available_cases()[0] == ("cpu", torch.float32)


def test_tflops_curve_on_small_cpu():
    curve = tflops_curve([32, 64], [("cpu", torch.float32)], repeats=1)
    assert list(curve) == ["cpu float32"]
    assert len(curve["cpu float32"]) == 2
    assert all(speed > 0 for speed in curve["cpu float32"])


def test_tflops_curve_skips_huge_cpu_size():
    curve = tflops_curve([8192], [("cpu", torch.float32)])
    assert math.isnan(curve["cpu float32"][0])
