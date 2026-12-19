"""The sampling-rate assumption against the report figure."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_8khz_fits_best_and_high_rates_pass_50hz():
    r = json.loads((ROOT / "results" / "report_figures.json").read_text())["fs_check"]
    best = min(r, key=lambda k: r[k]["startup_fit_mse"])
    assert best == "8000"
    for fs in ("24000", "32000", "44100", "48000"):
        assert r[fs]["gain_50"] > 0.5            # 50 Hz would be visible in the output
