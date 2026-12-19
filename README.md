# Band-pass FIR Filter on the TMS320C6713 DSK

> A 101-tap band-pass FIR filter (200 to 400 Hz) from a DSP lab on the TMS320C6713 board. This repository keeps the original C function, adds a portable C version and a Python design, and re-measures the lab results from the report's own graphs.

![C](https://img.shields.io/badge/C99-portable%20FIR-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![DSP](https://img.shields.io/badge/DSP-TMS320C6713-cc0000)
![Tests](https://img.shields.io/badge/tests-15%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

**Project status.** DSP lab work at ENSAM Rabat, Electrical Energy and Digital Industries program, academic year 2023/2024, done alone. In the lab the filter ran in Code Composer Studio 7, first in simulation, then on the DSK6713 board. The report keeps the FIR function (as a screenshot), the filter order and band, and three graphs. The coefficients, the sampling rate and the rest of the project were not kept. This repository transcribes the original function, **rebuilds the filter design** with a stated assumption for the sampling rate (8 kHz), and checks both against the report graphs. Nothing here ran on the board again.

---

## 2. Overview

### Short Explanation

A band-pass filter keeps one range of frequencies and removes the others. In the lab, the input was a mix of three tones and the filter had to keep only the one inside 200 to 400 Hz. The filter is a FIR: each output sample is a weighted sum of the last 101 input samples.

![Report figure 2: the input signal on the board, a mix of three tones](docs/images/report_input.png)

![Report figure 3: the output on the board, one clean tone](docs/images/report_board_output.png)

| | |
|---|---|
| **Problem** | Keep the tone inside 200 to 400 Hz and remove the others, in real time on a DSP. |
| **Lab solution** | FIR band-pass filter of order 100, written in C in Code Composer Studio, run in simulation and on the DSK6713. |
| **Added here** | The original function compiled on a PC, a portable C version (shift and circular buffer), a Python design with the same order and band, measurement of the report graphs, 15 tests. |

### Key results

| Result | Value | Source |
|---|---|---|
| Filter (from the report) | Order 100 (101 taps), cut-off 200 Hz and 400 Hz | Report |
| Output frequency, simulation | Report: 299 Hz from one period. Measured over 25 periods of the same graph: **300.0 Hz** | [report_figures.md](results/report_figures.md) |
| Output frequency, board | Report: 285.7 Hz from one period. Measured over 29 periods of the same graph: **299.9 Hz** | [report_figures.md](results/report_figures.md) |
| Input tones in report figure 2 | About 50 Hz, 300 Hz and 2000 Hz | [report_figures.md](results/report_figures.md) |
| Rebuilt design at 8 kHz (assumed) | 300 Hz: 0.0 dB; 50 Hz: −49.4 dB; 2000 Hz: −63.0 dB | [design.json](results/design.json) |
| Original C function | Gives the same output as the portable C and scipy, to within 1e-5 | `tests/test_c_filter.py` |

The board and the simulation give the same frequency. The 14 Hz gap in the report comes from reading one period by eye (3.5 ms instead of 3.33 ms).

---

## 3. Table of contents

1. [Band-pass FIR Filter on the TMS320C6713 DSK](#band-pass-fir-filter-on-the-tms320c6713-dsk)
2. [Overview](#2-overview)
3. [Table of contents](#3-table-of-contents)
4. [Key concepts](#4-key-concepts)
5. [Architecture](#5-architecture)
6. [How it works](#6-how-it-works)
7. [Project structure](#7-project-structure)
8. [How to run](#8-how-to-run)
9. [Results](#9-results)
10. [Configuration reference](#10-configuration-reference)
11. [Design decisions and limitations](#11-design-decisions-and-limitations)
12. [Possible extensions and FAQ](#12-possible-extensions-and-faq)
13. [Author and license](#13-author-and-license)

---

## 4. Key concepts

### Short Explanation

A FIR filter has no feedback, so it is always stable. With symmetric coefficients it delays all frequencies by the same time, which keeps the waveform shape.

| Concept | Meaning in this project |
|---|---|
| FIR | `y[n] = h[0] x[n] + h[1] x[n−1] + ... + h[100] x[n−100]` |
| Order and taps | Order 100 means 101 coefficients `h[k]`. |
| Delay line | Buffer of the last 101 input samples. |
| Linear phase | Symmetric `h` gives a constant delay of (N − 1) / 2 = 50 samples (6.25 ms at 8 kHz). |
| Window method | Ideal band-pass impulse response cut to 101 samples and multiplied by a window (Hamming here) to lower the side lobes. |
| Start-up transient | Until the delay line is full (100 samples after the input starts), the output uses only part of the coefficients. |

---

## 5. Architecture

### Short Explanation

Python designs the filter and writes the coefficients into a C header. The same header feeds three C implementations, and a small harness checks all three against scipy. A second script measures the report graphs.

```mermaid
flowchart LR
    DES["scripts/design_filter.py<br/>firwin, 101 taps, Hamming"] --> HDR["firmware/fir_coeffs.h"]
    HDR --> SH["firmware/fir.c<br/>shift version"]
    HDR --> CI["firmware/fir.c<br/>circular buffer"]
    HDR --> OR["original/fir_original.c<br/>lab function"]
    SH --> HAR["tests/c/filter_stdin.c"]
    CI --> HAR
    OR --> HAR
    HAR --> CMP["tests: compare with<br/>scipy.signal.lfilter"]
    IMG["report graphs<br/>docs/images/report_*.png"] --> MEAS["scripts/measure_report_figures.py<br/>periods, tones, fs check"]
```

| Part | Role |
|---|---|
| `original/fir_original.c` | The lab function, transcribed from the report screenshot |
| `firmware/` | Portable C filter, builds for the C6713 or a PC |
| `src/firdsp/design.py` | Filter design, response, test signal, C header writer |
| `src/firdsp/figures.py` | Reads a trace out of a CCS graph screenshot |

---

## 6. How it works

### Short Explanation

The original lab function multiplies and shifts in the same loop, from the oldest sample to the newest. The portable version keeps that loop and adds a circular-buffer variant that writes one sample instead of shifting 101.

### The original function

![Original FIR function in Code Composer Studio (report screenshot)](docs/images/report_code.png)

```c
float fir(float xn)
{
    int N= 101;
    int i;
    float yn =0;
    X_BUFFER[0]= xn ;
    for(i=N-1; i>=0;i--){
       yn= yn + X_BUFFER[i]*H[i];
       X_BUFFER[i+1]= X_BUFFER[i];
    }
    return yn;
}
```

1. The new sample goes into `X_BUFFER[0]`.
2. The loop goes from the oldest sample (`i = 100`) to the newest (`i = 0`). It adds `X_BUFFER[i] × H[i]` and moves each sample one place older.
3. Because the first move writes `X_BUFFER[101]`, the buffer needs 102 elements. The screenshot does not show the declaration (see [REVIEW.md](REVIEW.md), F1).

### Portable versions

| Version | Work per sample | Memory |
|---|---|---|
| `fir_shift_step` | 101 multiply-adds, 101 moves | N + 1 floats |
| `fir_circ_step` | 101 multiply-adds, 1 write | N floats |

Both take the coefficients as a pointer, so the same code runs with any filter up to 256 taps.

### Measuring the report graphs

The script finds the time axis tick marks (one every 5 ms, 17.85 pixels per ms), reads the blue trace column by column, and times every rising zero crossing. The frequency is the number of full periods divided by the time between the first and last crossing, so one misread point no longer matters.

---

## 7. Project structure

### Short Explanation

`original/` holds the lab code, `firmware/` the portable code, and `src/` the Python tools.

```text
fir-filter-dsp/
├── original/fir_original.c     lab function, transcribed
├── firmware/
│   ├── fir.h, fir.c            portable FIR: shift and circular buffer
│   └── fir_coeffs.h            generated coefficients (101 taps)
├── src/firdsp/
│   ├── design.py               design, response, test signal, C header
│   └── figures.py              read CCS graph screenshots
├── scripts/
│   ├── design_filter.py        coefficients, design results, figures
│   └── measure_report_figures.py  report graph measurements, fs check
├── tests/                      15 pytest tests, C harness in tests/c/
├── results/                    design.json, report_figures.md / .json, test output
├── docs/images/                report screenshots and new figures
├── REVIEW.md                   sources, findings, assumptions
├── requirements.txt
└── LICENSE
```

---

## 8. How to run

### Short Explanation

You need Python 3.11 or newer. The C tests run if `gcc` or `cc` is on the PATH and are skipped otherwise.

### Install and test

```bash
git clone https://github.com/c01des/fir-filter-dsp.git
cd fir-filter-dsp
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

Expected output: `15 passed`.

### Rebuild the coefficients and the measurements

```bash
python scripts/design_filter.py
python scripts/measure_report_figures.py
```

### Use the filter on the C6713

Add `firmware/fir.c`, `fir.h` and `fir_coeffs.h` to the CCS project and call the filter in the codec loop or interrupt:

```c
#include "fir.h"
#include "fir_coeffs.h"

static fir_circ_t filt;
/* once:            */ fir_circ_init(&filt, FIR_COEFFS, FIR_NUM_TAPS);
/* for each sample: */ out = fir_circ_step(&filt, in);
```

The coefficients assume 8 kHz. For another sampling rate, change `FS_HZ` in `src/firdsp/design.py` and run `design_filter.py` again. This port was not tested on the board.

---

## 9. Results

### Short Explanation

The rebuilt filter at 8 kHz reproduces the start-up and the steady output of the report simulation almost exactly. Measured over all visible periods, both report output graphs show 300 Hz.

### Rebuilt filter against the report

![Start-up of the filter output: report figure 1 and the simulation at 8 kHz](docs/images/report_vs_simulation.png)

Same input (three tones of amplitude 1), same order and band, Hamming window, 8 kHz. The two curves overlap from the first bump to steady state.

### Frequency response

![Frequency response of the rebuilt filter with the three input tones](docs/images/frequency_response.png)

| Quantity | Value |
|---|---|
| Gain at 300 Hz | 0.0 dB |
| Gain at 50 Hz | −49.4 dB |
| Gain at 2000 Hz | −63.0 dB |
| Gain at the cut-off frequencies 200 Hz and 400 Hz | −5.4 dB |
| −3 dB band | 224.6 Hz to 375.4 Hz |
| Delay | 50 samples, 6.25 ms at 8 kHz |

With 101 taps at 8 kHz the transition band is about as wide as the pass band, so the response has a rounded top instead of a flat one.

### Output frequency

| Graph | Report (one period by eye) | Measured (all periods) |
|---|---|---|
| Simulation output, figure 1 | 3.34 ms, 299 Hz | 3.334 ms, 300.0 Hz (25 periods) |
| Board output, figure 3 | 3.5 ms, 285.7 Hz | 3.334 ms, 299.9 Hz (29 periods) |

On the board graph, the shortest and longest single periods are 3.323 ms and 3.380 ms. No period comes close to 3.5 ms.

### Sampling-rate check

| fs | Gain at 50 Hz | Start-up fit to figure 1 (MSE) |
|---|---|---|
| 8 kHz | 0.003 | 0.0075 |
| 16 kHz | 0.167 | 0.0192 |
| 24 kHz | 0.588 | 0.198 |
| 48 kHz | 1.161 | 0.644 |

At 24 kHz and above, a 101-tap filter cannot remove the 50 Hz tone, and the report output shows no 50 Hz. 8 kHz fits the report best, under the Hamming-window assumption. The full table is in [report_figures.md](results/report_figures.md).

### Tests

| File | Tests | What is checked |
|---|---|---|
| `test_design.py` | 5 | 101 taps, symmetry and delay, gains at 50 / 300 / 2000 Hz, band edges, committed C header |
| `test_c_filter.py` | 4 | Shift, circular and original C against scipy, impulse response, noise input, steady amplitude |
| `test_report_figures.py` | 5 | Report arithmetic, 300 Hz on both output graphs, axis calibration, three input tones |
| `test_fs_check.py` | 1 | 8 kHz fits best; 24 kHz and above pass 50 Hz |

---

## 10. Configuration reference

### Short Explanation

Order and band come from the report. Sampling rate and window are assumptions, kept in one place.

| Setting | Value | Source |
|---|---|---|
| Order | 100 (101 taps) | Report |
| Cut-off frequencies | 200 Hz and 400 Hz | Report |
| Sampling rate | 8 kHz | Assumption, checked against figure 1 (`FS_HZ` in `design.py`) |
| Window | Hamming | Assumption (`scipy.signal.firwin` default) |
| Test input | 50 + 300 + 2000 Hz, amplitude 1 each | Read from report figure 2 |
| Maximum taps in C | 256 | `FIR_MAX_TAPS` in `fir.h` |

---

## 11. Design decisions and limitations

### Short Explanation

The original code is kept as it was, and every new number is checked against the report graphs. The cost is that the coefficients are a rebuild, not the lab ones.

### Design decisions

- **Keep the lab function unchanged.** Only the two missing declarations are added, so the original loop is tested as written.
- **Measure over many periods.** Timing 25 to 29 periods brings the reading error below 0.5 Hz, against about ±9 Hz for one period read to 0.1 ms.
- **Test the assumption.** The 8 kHz rate is not just stated: the script compares six rates with the report graph.
- **Float, not fixed point.** The C6713 has a floating-point unit, and the lab code used `float`.

### Limitations

- **Rebuilt coefficients.** The lab coefficients were lost. The rebuild matches the report graph closely, but the design tool used in the lab is unknown.
- **Assumed sampling rate.** 8 kHz is the best fit, not a recorded value.
- **No board test.** The portable C code builds with a PC compiler. It was not run on a C6713 for this repository.
- **Measurements from screenshots.** Their accuracy is limited by the image resolution (0.056 ms per pixel).

---

## 12. Possible extensions and FAQ

### Short Explanation

The next steps are running the portable code on the board and measuring its cycle count, and comparing other designs of the same order.

```mermaid
flowchart LR
    A["Run fir_circ_step<br/>on the DSK6713"] --> B["Measure cycles<br/>per sample"]
    B --> C["Compare with<br/>equiripple design"]
    C --> D["Fixed-point version<br/>for a C64x DSP"]
```

- Run the circular-buffer version on the board and compare its cycle count with the shift version.
- Design the same filter with the Parks-McClellan (equiripple) method and compare the band edges.

### FAQ

**Why do the report results differ (299 Hz and 285.7 Hz)?** Each comes from one period read by eye on a graph. Measured over all periods, both graphs give 300 Hz.

**Why does the output start late?** The delay line starts empty. The output follows the input fully once 100 samples have entered (12.5 ms at 8 kHz). The report says the filter "adjusts its coefficients" during this time; in a FIR the coefficients are fixed, only the buffer fills.

**Is 8 kHz sure?** No. It is the rate that fits the report graph best when the design uses a Hamming window.

---

## 13. Author and license

**Raja Elhassan** ([c01des](https://github.com/c01des))

Released under the [MIT License](LICENSE).
