/* B2: one trial of millisecond LIF dynamics.
   K1 excitatory populations (K units + 1 "fresh change" population), ne LIF neurons each, plus a shared pool of ni LIF
   inhibitory interneurons (E -> I -> E, all-to-all). The outcome arrives as the given input spike counts (Ni tuned input
   neurons) spread at random times over the window. Synapse from input i to population k carries log-ratio lr[k*Ni+i]
   (log of the unit's synaptic bump relative to uniform). Each population also gets a tonic bias (log prior + own constants).
   Output: spike counts per E population (counted from t_count on) and the I-pool spike count.
   prm: 0 Tw(ms) 1 dt 2 tau_m 3 tau_s 4 tau_ie (I->E syn) 5 G 6 I0 7 sigma 8 J_EI 9 J_IE 10 ne 11 ni 12 t_count 13 t_ref
        14 n_expected (input spikes per window) 15 tau_mi (I membrane) 16 J_EE (self-excitation within a population) 17 I0_i */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static uint64_t S0, S1;
static inline uint64_t xr(void) { uint64_t s1 = S0; const uint64_t s0 = S1; S0 = s0; s1 ^= s1 << 23; S1 = s1 ^ s0 ^ (s1 >> 17) ^ (s0 >> 26); return S1 + s0; }
static inline double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }
static int have = 0; static double gsave;
static inline double gr(void) {
    if (have) { have = 0; return gsave; }
    double u, v, s; do { u = 2 * ur() - 1; v = 2 * ur() - 1; s = u * u + v * v; } while (s >= 1 || s == 0);
    s = sqrt(-2 * log(s) / s); gsave = v * s; have = 1; return u * s;
}

int lif_trial(int K1, int Ni, const double *cnt_in, const double *lr, const double *bias, const double *prm, uint64_t seed, double *out) {
    double Tw = prm[0], dt = prm[1], tm = prm[2], ts = prm[3], tie = prm[4], G = prm[5], I0 = prm[6], sg = prm[7];
    double JEI = prm[8], JIE = prm[9]; int ne = (int)prm[10], ni = (int)prm[11]; double tc = prm[12], tref = prm[13];
    double nexp = prm[14], tmi = prm[15], JEE = prm[16], I0i = prm[17];
    int nst = (int)(Tw / dt + .5), cst = (int)(tc / dt + .5), rst = (int)(tref / dt + .5);
    S0 = seed * 0x9E3779B97F4A7C15ULL + 1; S1 = (seed ^ 0xD1B54A32D192ED03ULL) * 0xBF58476D1CE4E5B9ULL + 7; have = 0;
    for (int i = 0; i < 20; i++) xr();
    double *inc = calloc((size_t)nst * K1, sizeof(double));
    double rin = nexp / Tw;                      /* expected input spikes per ms */
    double sc = 1.0 / (rin * ts);                /* steady-state syn trace = mean log-ratio per spike */
    for (int i = 0; i < Ni; i++) {
        int c = (int)cnt_in[i];
        for (int q = 0; q < c; q++) {
            int st = (int)(ur() * nst); if (st >= nst) st = nst - 1;
            for (int k = 0; k < K1; k++) inc[st * K1 + k] += lr[k * Ni + i] * sc;
        }
    }
    int NE = K1 * ne;
    double *V = calloc(NE, sizeof(double)), *Vi = calloc(ni > 0 ? ni : 1, sizeof(double));
    int *ref = calloc(NE, sizeof(int)), *refi = calloc(ni > 0 ? ni : 1, sizeof(int));
    double *s = calloc(K1, sizeof(double)), *ee = calloc(K1, sizeof(double)); int *spk_prev = calloc(K1, sizeof(int));
    for (int j = 0; j < NE; j++) V[j] = ur() * .5;
    for (int j = 0; j < ni; j++) Vi[j] = ur() * .5;
    double ds = exp(-dt / ts), di = exp(-dt / tie), am = dt / tm, ami = dt / tmi, nz = sg * sqrt(2 * dt / tm), nzi = sg * sqrt(2 * dt / tmi);
    double gI = 0, gE = 0; int nE_prev = 0, nI_prev = 0;
    for (int k = 0; k < K1; k++) out[k] = 0; out[K1] = 0;
    for (int t = 0; t < nst; t++) {
        /* synaptic traces: input evidence, I->E inhibition, E->I excitation, within-pop self excitation */
        gI = gI * di + JIE * nI_prev / (ni > 0 ? ni : 1) / tie;
        gE = gE * di + JEI * nE_prev / (double)NE / tie;
        for (int k = 0; k < K1; k++) { s[k] = s[k] * ds + inc[t * K1 + k]; ee[k] = ee[k] * ds + JEE * spk_prev[k] / (double)ne / ts; spk_prev[k] = 0; }
        int nE = 0, nI = 0;
        for (int k = 0; k < K1; k++) {
            if (bias[k] < -1e3) continue;            /* dead population: no neurons */
            double Ik = I0 + G * (bias[k] + s[k]) - gI + ee[k];
            for (int q = 0; q < ne; q++) {
                int j = k * ne + q;
                if (ref[j] > 0) { ref[j]--; continue; }
                V[j] += am * (Ik - V[j]) + nz * gr();
                if (V[j] >= 1.) { V[j] = 0.; ref[j] = rst; nE++; spk_prev[k]++; if (t >= cst) out[k] += 1; }
            }
        }
        for (int j = 0; j < ni; j++) {
            if (refi[j] > 0) { refi[j]--; continue; }
            Vi[j] += ami * (I0i + gE - Vi[j]) + nzi * gr();
            if (Vi[j] >= 1.) { Vi[j] = 0.; refi[j] = rst; nI++; if (t >= cst) out[K1] += 1; }
        }
        nE_prev = nE; nI_prev = nI;
    }
    free(inc); free(V); free(Vi); free(ref); free(refi); free(s); free(ee); free(spk_prev);
    return 0;
}
