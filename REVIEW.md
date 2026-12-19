# Review notes

This file lists where each part of the repository comes from, what was rebuilt, what was found, and what is still open.

## 1. Sources

| Source | Location in your folders | Used for |
|---|---|---|
| DSP lab report, Word version | `Projects/New S1-S2/` (the .docx named after the course) | Text, the code screenshot and the three CCS graphs (taken from the .docx at full resolution) |
| Same report, PDF version (4 pages) | `Projects/New S1-S2/RAJA-ELHASSAN.pdf` | Same content; used to check the text |
| Your answer to Q4 | Chat | Sampling rate not known |

The report names Raja Elhassan as the only author, academic year 2023/2024. No CCS project, coefficient file or source file was found.

## 2. What is original and what is rebuilt

| Item | Status |
|---|---|
| `fir()` function body | Original, transcribed character by character from the screenshot (lines 48 to 60) |
| `docs/images/report_*.png` | Original screenshots from the report (code, input, simulation output, board output) |
| Order 100, cut-off frequencies 200 and 400 Hz, 299 Hz and 285.714 Hz | From the report |
| Declarations of `H` and `X_BUFFER` in `original/fir_original.c` | Added so the file compiles (see F1) |
| Coefficients, `firmware/`, `src/`, `scripts/`, tests, new figures | Rebuilt or added for this repository |

The report itself is not included (supervisor name, school logos). Every value used is cited in the README.

## 3. Findings

| # | Finding | Effect in this repository |
|---|---|---|
| F1 | The loop writes `X_BUFFER[i+1]` with `i = N − 1 = 100`, so `X_BUFFER` needs 102 elements. The declaration is not in the screenshot; with 101 elements the write would go past the end of the array. | Declared with 102 elements; `fir_shift_t` keeps N + 1 slots |
| F2 | The text calls the function `FIR_filter(float xn)`; the screenshot shows `float fir(float xn)`. | Screenshot name kept |
| F3 | The text says "carte C7613"; the board is the C6713 (as written elsewhere in the report). | C6713 used |
| F4 | The board frequency 285.714 Hz comes from one period read as 3.5 ms. Measured over 29 periods on the same graph, the period is 3.334 ms (299.9 Hz); no single period exceeds 3.380 ms. The report explains the gap by component variations and environment; the measurement shows it is a reading error. | Both values shown in the README |
| F5 | The simulation period is written `T = T1 − T2 = 114.5 − 111.16` with T1 after T2, while the board calculation uses `T2 − T1`. The result (3.34 ms) is right. | None |
| F6 | The report says the transient happens because the filter "needs time to adjust its coefficients". FIR coefficients are fixed; the transient lasts until the delay line is full (100 samples). | Explained in the FAQ |
| F7 | Sampling rate, coefficients, window and input signal are not given in the report. | See assumptions |

## 4. Assumptions

| # | Assumption | Why |
|---|---|---|
| A1 | Sampling rate 8 kHz | Not recorded (your answer to Q4). Of six codec rates from 8 to 48 kHz, 8 kHz gives the closest start-up to report figure 1, and rates of 24 kHz and above would let the 50 Hz tone through, which figure 3 does not show |
| A2 | Hamming window design (`scipy.signal.firwin`) | Common default; the lab design tool is unknown. With it, the simulated output overlaps report figure 1 |
| A3 | Input = three sine waves at 50, 300 and 2000 Hz, amplitude 1 each | Spectrum of the digitized report figure 2 shows peaks near 50, 301 and 1998 Hz; the trace reaches about ±2.9, and the output amplitude is 1 |
| A4 | Time axis of the CCS graphs: one major tick every 5 ms | Tick labels "+5, +10, ..." in the graphs |

## 5. Tests

| Check | Result |
|---|---|
| `python -m pytest` (Python 3.14, gcc 13.2, Windows 10) | 15 passed ([output](results/test_output.txt)) |
| C build flags | `-std=c99 -O2 -Wall -Wextra -Werror -pedantic`, no warnings |
| Fresh clone and fresh virtual environment | 15 passed; both scripts give output identical to the committed files |
| Mermaid diagrams | 2 diagrams render with mermaid-cli 11 |

Not tested: the code on a C6713 board; Linux and macOS. The clone URL works only after the repository is published.

## 6. Open questions

None.
