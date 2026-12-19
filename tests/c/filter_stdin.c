/* Host harness: reads one float per line on stdin, writes three columns
   (shift version, circular version, original lab function) on stdout. */
#include <stdio.h>
#include <string.h>

#include "fir.h"
#include "fir_coeffs.h"

extern float H[101];
float fir(float xn);

int main(void)
{
    fir_shift_t a;
    fir_circ_t b;
    float xn;
    if (fir_shift_init(&a, FIR_COEFFS, FIR_NUM_TAPS) || fir_circ_init(&b, FIR_COEFFS, FIR_NUM_TAPS))
        return 1;
    memcpy(H, FIR_COEFFS, sizeof H);
    while (scanf("%f", &xn) == 1)
        printf("%.9g %.9g %.9g\n", fir_shift_step(&a, xn), fir_circ_step(&b, xn), fir(xn));
    return 0;
}
