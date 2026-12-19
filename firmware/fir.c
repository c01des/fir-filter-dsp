#include "fir.h"

int fir_shift_init(fir_shift_t *f, const float *h, size_t n)
{
    size_t i;
    if (!h || n == 0 || n > FIR_MAX_TAPS)
        return -1;
    f->h = h;
    f->n = n;
    for (i = 0; i <= n; i++)
        f->x[i] = 0.0f;
    return 0;
}

/* y[n] = sum h[k] x[n-k]; x[k] holds x[n-k]. Multiply and shift in one pass,
   from the oldest sample to the newest, as in the lab code. */
float fir_shift_step(fir_shift_t *f, float xn)
{
    size_t k = f->n;
    float yn = 0.0f;
    f->x[0] = xn;
    while (k-- > 0) {
        yn += f->x[k] * f->h[k];
        f->x[k + 1] = f->x[k];
    }
    return yn;
}

int fir_circ_init(fir_circ_t *f, const float *h, size_t n)
{
    size_t i;
    if (!h || n == 0 || n > FIR_MAX_TAPS)
        return -1;
    f->h = h;
    f->n = n;
    f->head = 0;
    for (i = 0; i < n; i++)
        f->x[i] = 0.0f;
    return 0;
}

float fir_circ_step(fir_circ_t *f, float xn)
{
    size_t k, idx;
    float yn = 0.0f;
    f->head = (f->head == 0) ? f->n - 1 : f->head - 1;
    f->x[f->head] = xn;
    idx = f->head;
    for (k = 0; k < f->n; k++) {
        yn += f->h[k] * f->x[idx];
        idx = (idx + 1 == f->n) ? 0 : idx + 1;
    }
    return yn;
}
