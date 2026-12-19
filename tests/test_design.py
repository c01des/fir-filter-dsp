"""Filter design: order, band, linear phase, generated C header."""
import re
from pathlib import Path

import numpy as np
import pytest

from firdsp import design as d

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def h():
    return d.design()


def test_order_and_taps(h):
    assert len(h) == 101 and d.ORDER == 100


def test_linear_phase(h):
    assert np.allclose(h, h[::-1])
    assert d.group_delay_s() == pytest.approx(6.25e-3)


def test_gains(h):
    g = d.gain_db(h, [50, 300, 2000])
    assert abs(g[1]) < 0.1            # 300 Hz passes
    assert g[0] < -40 and g[2] < -40  # 50 Hz and 2000 Hz are removed


def test_half_power_band_inside_cutoffs(h):
    lo, hi = d.band_edges(h)
    assert 200 < lo < 250 and 350 < hi < 400
    # the band is narrow next to the transition width, so the cut-offs sit near -5.4 dB, not -6 dB
    assert d.gain_db(h, [200, 400]) == pytest.approx([-5.4, -5.4], abs=0.1)


def test_committed_header_matches_design(h):
    text = (ROOT / "firmware" / "fir_coeffs.h").read_text(encoding="utf-8")
    values = [float(v) for v in re.findall(r"(-?\d\.\d+e[+-]\d+)f", text)]
    assert len(values) == 101
    assert np.allclose(values, h, rtol=1e-6, atol=1e-12)
