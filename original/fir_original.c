/*
 * Original FIR function from the DSP lab report (2023/2024), transcribed
 * from the Code Composer Studio screenshot (docs/images/report_code.png,
 * lines 48 to 60). The function body is unchanged.
 *
 * The screenshot does not show the declarations of H and X_BUFFER. The two
 * declarations below are added so the file compiles; see REVIEW.md, F1.
 */

float H[101];          /* added: the 101 coefficients (lost) */
float X_BUFFER[102];   /* added: the loop writes X_BUFFER[N], so N + 1 elements are needed */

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
