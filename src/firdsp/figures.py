"""Read a trace out of a Code Composer Studio graph screenshot.

Used to measure the output frequency in the report figures over many periods
instead of reading one period by eye. The time axis is calibrated from the
tick marks (one major tick every 5 ms in these graphs).
"""
import numpy as np
from PIL import Image

TICK_MS = 5.0


def digitize(path, tick_ms=TICK_MS):
    """Return (t_ms, y) with y in pixels, positive up, one point per pixel column."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = (r < 80) & (g < 80) & (b < 80)
    axis_row = int(dark.sum(1).argmax())                       # the x axis line
    below = dark[axis_row + 2:axis_row + 8].sum(0)
    cols = np.where(below >= 4)[0]                            # tick marks
    groups = np.split(cols, np.where(np.diff(cols) > 1)[0] + 1)
    ticks = np.array([grp.mean() for grp in groups if len(grp)])
    px_per_ms, x0 = np.polyfit(np.arange(len(ticks)) * tick_ms, ticks, 1)
    blue = (b > 150) & (r < 120) & (g < 120)
    blue[axis_row - 2:] = False
    t, y = [], []
    for x in range(int(ticks[0]) + 2, a.shape[1] - 3):
        rows = np.where(blue[:, x])[0]
        if len(rows):
            t.append((x - x0) / px_per_ms)
            y.append(-rows.mean())
    return np.array(t), np.array(y), float(px_per_ms)


def rising_crossings(t, y, hysteresis=0.3):
    """Times where y crosses its mid level going up (with hysteresis against noise)."""
    y = y - (y.max() + y.min()) / 2
    amp = y.max()
    out, armed = [], False
    for i in range(len(y) - 1):
        if y[i] < -hysteresis * amp:
            armed = True
        if armed and y[i] <= 0 < y[i + 1]:
            out.append(t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i]))
            armed = False
    return np.array(out)


def frequency_hz(path, t_from_ms=0.0):
    """Mean frequency over all full periods after t_from_ms."""
    t, y, px_per_ms = digitize(path)
    keep = t >= t_from_ms
    tc = rising_crossings(t[keep], y[keep])
    periods = np.diff(tc)
    return {"periods": int(len(periods)), "frequency_hz": float(len(periods) / (tc[-1] - tc[0]) * 1000),
            "period_ms_mean": float(periods.mean()), "period_ms_min": float(periods.min()),
            "period_ms_max": float(periods.max()), "span_ms": float(tc[-1] - tc[0]),
            "px_per_ms": px_per_ms}


def spectrum_peaks(path, n_peaks=3, min_sep_hz=100.0):
    """Main frequencies of a dense trace, from the middle of each pixel column."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = (r < 80) & (g < 80) & (b < 80)
    _, _, px_per_ms = digitize(path)
    axis_row = int(dark.sum(1).argmax())
    trace = ((b > 150) & (r < 120) & (g < 120)) | dark
    trace[axis_row - 2:] = False
    first_tick = int(np.where(dark[axis_row + 2:axis_row + 8].sum(0) >= 4)[0][0])
    trace[:, :first_tick + 2] = False
    mid = []
    for x in range(first_tick + 2, a.shape[1] - 10):
        rows = np.where(trace[:, x])[0]
        mid.append(-(rows.min() + rows.max()) / 2 if len(rows) else np.nan)
    mid = np.nan_to_num(np.array(mid) - np.nanmean(mid))
    fs_px = px_per_ms * 1000
    spec = np.abs(np.fft.rfft(mid * np.hanning(len(mid))))
    f = np.fft.rfftfreq(len(mid), 1 / fs_px)
    peaks = []
    for i in np.argsort(spec)[::-1]:
        if f[i] > 10 and all(abs(f[i] - p) > min_sep_hz for p in peaks):
            peaks.append(float(f[i]))
        if len(peaks) == n_peaks:
            break
    return sorted(peaks), float(f[1] - f[0])
