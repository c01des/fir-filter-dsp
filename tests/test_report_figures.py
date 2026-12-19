"""Measurements on the report screenshots."""
from pathlib import Path

import pytest

from firdsp import figures

IMG = Path(__file__).resolve().parent.parent / "docs" / "images"


def test_report_arithmetic():
    assert 1 / 3.34e-3 == pytest.approx(299.4, abs=0.1)   # report: 299 Hz
    assert 1 / 3.5e-3 == pytest.approx(285.714, abs=1e-3)  # report: 285.714 Hz


def test_simulation_output_is_300_hz():
    m = figures.frequency_hz(IMG / "report_sim_output.png", t_from_ms=15)
    assert m["periods"] >= 20
    assert m["frequency_hz"] == pytest.approx(300, abs=1)


def test_board_output_is_300_hz_not_285():
    m = figures.frequency_hz(IMG / "report_board_output.png")
    assert m["periods"] >= 25
    assert m["frequency_hz"] == pytest.approx(300, abs=1)
    assert m["period_ms_max"] < 3.45            # no single period is 3.5 ms


def test_time_axis_calibration():
    _, _, px_per_ms = figures.digitize(IMG / "report_board_output.png")
    assert px_per_ms == pytest.approx(17.85, abs=0.05)


def test_input_has_three_tones():
    peaks, resolution = figures.spectrum_peaks(IMG / "report_input.png")
    assert peaks == pytest.approx([50, 300, 2000], abs=resolution)
