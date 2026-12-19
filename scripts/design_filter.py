"""Design the band-pass filter, write the C coefficients and the design figures.

    python scripts/design_filter.py

Writes firmware/fir_coeffs.h, results/design.json, docs/images/frequency_response.png
and docs/images/three_tone_filtering.png.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from firdsp import design as d  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
TONES = (50.0, 300.0, 2000.0)


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=TEXT, labelsize=9)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    h = d.design()
    (ROOT / "firmware" / "fir_coeffs.h").write_text(d.c_header(h), encoding="utf-8", newline="\n")
    lo, hi = d.band_edges(h)
    tone_db = d.gain_db(h, TONES) + 0.0
    result = {
        "assumed_fs_hz": d.FS_HZ, "num_taps": len(h), "order": len(h) - 1, "band_hz": list(d.BAND_HZ),
        "window": "hamming", "minus_3db_edges_hz": [round(lo, 1), round(hi, 1)],
        "peak_gain_db": round(float(d.gain_db(h, np.linspace(150, 450, 3001)).max()), 3),
        "gain_db_at": {f"{f:g} Hz": round(float(g), 2) for f, g in zip(TONES, tone_db)},
        "gain_db_at_cutoffs": [round(float(g), 2) for g in d.gain_db(h, list(d.BAND_HZ))],
        "group_delay_ms": round(d.group_delay_s() * 1000, 3),
        "symmetric": bool(np.allclose(h, h[::-1])),
    }
    (ROOT / "results" / "design.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    f = np.linspace(0, 2500, 5001)
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    style(ax)
    ax.axvspan(*d.BAND_HZ, color=AQUA, alpha=0.12, lw=0)
    ax.text(300, -97, "pass band\n200 to 400 Hz", ha="center", va="bottom", fontsize=8, color=TEXT)
    ax.plot(f, d.gain_db(h, f), color=BLUE, lw=2)
    for tone, g in zip(TONES, tone_db):
        ax.plot([tone], [g], "o", ms=8, color=ORANGE, mec="white", mew=2, zorder=5)
        ax.annotate(f"{tone:g} Hz: {abs(g) if abs(g) < 0.05 else g:.1f} dB", (tone, g), xytext=(10, 4), textcoords="offset points",
                    fontsize=8, color=TEXT)
    ax.set_ylim(-100, 12)
    ax.set_xlim(0, 2500)
    ax.set_xlabel("Frequency [Hz]", color=TEXT)
    ax.set_ylabel("Gain [dB]", color=TEXT)
    ax.set_title(f"Band-pass FIR, 101 taps, Hamming window, fs = {d.FS_HZ / 1000:g} kHz (assumed)",
                 color=TEXT, fontsize=11, loc="left")
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "images" / "frequency_response.png")
    plt.close(fig)

    t, x = d.three_tones(0.1, freqs=TONES)
    y = signal.lfilter(h, 1.0, x)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 4.4), dpi=150, sharex=True)
    for ax in (a1, a2):
        style(ax)
    a1.plot(t * 1000, x, color=MUTED, lw=0.8)
    a1.set_ylabel("Input", color=TEXT)
    a1.set_title("Simulated three-tone input (50, 300, 2000 Hz) and filter output", color=TEXT,
                 fontsize=11, loc="left")
    a2.plot(t * 1000, y, color=BLUE, lw=1.6)
    a2.axvline(d.group_delay_s() * 1000, color=TEXT, lw=1, ls="--")
    a2.text(d.group_delay_s() * 1000 - 1, 1.2, "group delay\n6.25 ms", fontsize=8, color=TEXT, ha="right")
    a2.axvline((len(h) - 1) / d.FS_HZ * 1000, color=TEXT, lw=1, ls=":")
    a2.text((len(h) - 1) / d.FS_HZ * 1000 + 1, -1.45, "delay line full (100 samples)", fontsize=8, color=TEXT)
    a2.set_ylim(-1.6, 1.6)
    a2.set_ylabel("Output", color=TEXT)
    a2.set_xlabel("Time [ms]", color=TEXT)
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "images" / "three_tone_filtering.png")
    plt.close(fig)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
