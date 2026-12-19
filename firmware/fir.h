/*
 * Portable single-precision FIR filter, one sample in, one sample out.
 * Plain C99, no DSP intrinsics: it builds for the TMS320C6713 (CCS) and for
 * a PC compiler.
 */
#ifndef FIR_H
#define FIR_H

#include <stddef.h>

#define FIR_MAX_TAPS 256

/* Delay-line version: same algorithm as the lab code (shift every sample). */
typedef struct {
    const float *h;
    size_t n;
    float x[FIR_MAX_TAPS + 1];   /* one extra slot for the shift, as in the lab code */
} fir_shift_t;

/* Circular-buffer version: no shifting, one write per sample. */
typedef struct {
    const float *h;
    size_t n;
    size_t head;                 /* index of the newest sample */
    float x[FIR_MAX_TAPS];
} fir_circ_t;

int   fir_shift_init(fir_shift_t *f, const float *h, size_t n);
float fir_shift_step(fir_shift_t *f, float xn);

int   fir_circ_init(fir_circ_t *f, const float *h, size_t n);
float fir_circ_step(fir_circ_t *f, float xn);

#endif
