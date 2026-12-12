/* E1 feasibility: a bump attractor on a line of position-tuned LIF neurons holds a unit's running average (its mean m).
   Np positions x nper neurons. Recurrent excitation between positions with a Gaussian profile (width we positions), saturating slow
   (NMDA-like) synapses, plus global inhibition from the whole population -> one persistent bump. State persists across calls.
   During the first t_in ms of a call, input current g * pattern[pos] (the outcome's input spike pattern, normalized to peak 1) is added,
   pulling the bump toward the outcome; g sets how far (learning rate). Returns spike counts per position for the whole call.
   prm: 0 T 1 tau_m 2 tau_s 3 Jexc 4 we 5 Jinh 6 b0 7 sigma 8 g 9 t_in 10 t_ref 11 Ks (saturation) */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static uint64_t S0, S1;
static inline uint64_t xr(void) { uint64_t s1 = S0; const uint64_t s0 = S1; S0 = s0; s1 ^= s1 << 23; S1 = s1 ^ s0 ^ (s1 >> 17) ^ (s0 >> 26); return S1 + s0; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }
static int have = 0; static double gsave;
static inline double gr(void) {
    if (have) { have = 0; return gsave; }
    double u, v, s; do { u = 2 * ur() - 1; v = 2 * ur() - 1; s = u * u + v * v; } while (s >= 1 || s == 0);
    s = sqrt(-2 * log(s) / s); gsave = v * s; have = 1; return u * s;
}
int bump_step(int Np, int nper, double *V, int *ref, double *sp, const double *pat, const double *prm, uint64_t seed, double *out) {
    int T = (int)prm[0]; double tm = prm[1], ts = prm[2], Je = prm[3], we = prm[4], Ji = prm[5], b0 = prm[6], sg = prm[7], g = prm[8];
    int tin = (int)prm[9], rst = (int)prm[10]; double Ks = prm[11];
    S0 = seed * 0x9E3779B97F4A7C15ULL + 5; S1 = (seed ^ 0xD1B54A32D192ED03ULL) * 0xBF58476D1CE4E5B9ULL + 13; have = 0;
    for (int i = 0; i < 20; i++) xr();
    double *W = malloc(sizeof(double) * Np * Np), *rec = malloc(sizeof(double) * Np), *se = malloc(sizeof(double) * Np);
    for (int i = 0; i < Np; i++) { double z = 0; for (int j = 0; j < Np; j++) { double d = (i - j) / we; W[i * Np + j] = exp(-.5 * d * d); z += W[i * Np + j]; }
        for (int j = 0; j < Np; j++) W[i * Np + j] /= (z / Np); }          /* row-normalized so total excitation scales with mean activity */
    double am = 1.0 / tm, nz = sg * sqrt(2.0 / tm), ds = exp(-1.0 / ts);
    for (int p = 0; p < Np; p++) out[p] = 0;
    for (int t = 0; t < T; t++) {
        double tot = 0;
        for (int j = 0; j < Np; j++) { se[j] = Ks > 0 ? sp[j] / (1 + sp[j] / Ks) : sp[j]; tot += se[j]; }
        double inh = Ji * tot / Np;
        for (int i = 0; i < Np; i++) { double r = 0; for (int j = 0; j < Np; j++) r += W[i * Np + j] * se[j]; rec[i] = r / Np; }
        for (int p = 0; p < Np; p++) {
            double I = b0 + Je * rec[p] - inh + (t < tin ? g * pat[p] : 0.); int k = 0;
            for (int q = 0; q < nper; q++) {
                int j = p * nper + q;
                if (ref[j] > 0) { ref[j]--; continue; }
                V[j] += am * (I - V[j]) + nz * gr();
                if (V[j] >= 1.) { V[j] = 0.; ref[j] = rst; k++; }
            }
            sp[p] = sp[p] * ds + (double)k / nper / ts;
            out[p] += k;
        }
    }
    free(W); free(rec); free(se); return 0;
}
