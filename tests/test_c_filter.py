"""Build the C filters (portable and original lab function) and compare with scipy."""
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from scipy import signal

from firdsp import design as d

ROOT = Path(__file__).resolve().parent.parent
CC = shutil.which("gcc") or shutil.which("cc")


@pytest.fixture(scope="module")
def run_c(tmp_path_factory):
    if CC is None:
        pytest.skip("no C compiler on the PATH")
    exe = tmp_path_factory.mktemp("c") / "filter_stdin"
    subprocess.run([CC, "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
                    "-I", str(ROOT / "firmware"), str(ROOT / "firmware" / "fir.c"),
                    str(ROOT / "original" / "fir_original.c"), str(ROOT / "tests" / "c" / "filter_stdin.c"),
                    "-o", str(exe)], check=True)

    def run(x):
        out = subprocess.run([str(exe)], input="\n".join(f"{v:.9g}" for v in x), capture_output=True,
                             text=True, check=True).stdout
        return np.loadtxt(out.splitlines()).reshape(-1, 3)
    return run


def test_matches_scipy_on_three_tones(run_c):
    _, x = d.three_tones(0.1)
    ref = signal.lfilter(d.design(), 1.0, x)
    y = run_c(x)
    assert y.shape == (len(x), 3)
    for col in range(3):                       # shift, circular, original lab function
        assert np.max(np.abs(y[:, col] - ref)) < 1e-5


def test_impulse_response_is_the_coefficients(run_c):
    x = np.zeros(120)
    x[0] = 1.0
    y = run_c(x)
    h = d.design()
    assert np.allclose(y[:101, 0], h, atol=1e-7)
    assert np.allclose(y[101:, :], 0, atol=1e-9)


def test_versions_agree_on_noise(run_c):
    x = np.random.default_rng(1).normal(size=2000)
    y = run_c(x)
    assert np.max(np.abs(y[:, 0] - y[:, 1])) < 1e-5
    assert np.max(np.abs(y[:, 0] - y[:, 2])) < 1e-5


def test_steady_state_amplitude_at_300_hz(run_c):
    _, x = d.three_tones(0.2)
    y = run_c(x)[:, 1]
    steady = y[200:]                           # after the 100-sample delay line has filled
    assert steady.max() == pytest.approx(1.0, abs=0.01)
