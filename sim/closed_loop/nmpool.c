/* D1: continuous millisecond LIF memory for the neuromodulator organ (bistable pools, Koulakov-style robust integrator).
   P pools x n LIF neurons. Each pool excites itself through a slow (NMDA-like) synapse, so it sits stably "up" (firing) or "down".
   State (V, refractory counters, slow synaptic traces) is passed in and out, so the network runs continuously across trials.
   One call simulates T ms (dt = 1 ms). Input arrives as brief pulses from the change signal: up-pulses (excitatory) and down-pulses
   (inhibitory), each aimed at one random pool, at random times in the first t_in ms. A pulse can flip its target pool.
   prm: 0 T 1 tau_m 2 tau_s(slow self-exc) 3 J (self-exc) 4 b0 (bias centre) 5 b_spread (bias heterogeneity across pools) 6 sigma
        7 A_up 8 A_dn 9 pulse_ms 10 t_in 11 t_ref 12 mistune (relative change of J; 0 = nominal) 13 Ksat (saturation of the slow synapse; 0 = none) 14 pulse_ms_down (width of inhibitory pulses)
   out[p] = spike count of pool p in this call. */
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
int nm_pools(int P, int n, double *V, int *ref, double *sp, int n_up, int n_dn, const double *prm, uint64_t seed, double *out) {
    int T = (int)prm[0]; double tm = prm[1], ts = prm[2], J = prm[3] * (1 + prm[12]), b0 = prm[4], bsp = prm[5], sg = prm[6];
    double Au = prm[7], Ad = prm[8]; int pw = (int)prm[9], tin = (int)prm[10], rst = (int)prm[11]; double Ks = prm[13]; int pwd = (int)prm[14];
    S0 = seed * 0x9E3779B97F4A7C15ULL + 3; S1 = (seed ^ 0xD1B54A32D192ED03ULL) * 0xBF58476D1CE4E5B9ULL + 11; have = 0;
    for (int i = 0; i < 20; i++) xr();
    double *ext = calloc((size_t)P * T, sizeof(double));               /* pulse current per pool per ms */
    for (int q = 0; q < n_up + n_dn; q++) {
        int p = (int)(ur() * P); if (p >= P) p = P - 1;
        int t0 = (int)(ur() * tin); double a = q < n_up ? Au : -Ad; int w = q < n_up ? pw : pwd;
        for (int t = t0; t < t0 + w && t < T; t++) ext[(size_t)p * T + t] += a;
    }
    double am = 1.0 / tm, nz = sg * sqrt(2.0 / tm), ds = exp(-1.0 / ts);
    for (int p = 0; p < P; p++) out[p] = 0;
    for (int t = 0; t < T; t++) {
        for (int p = 0; p < P; p++) {
            double b = b0 + bsp * ((p + .5) / P - .5);                  /* graded biases: staircase of thresholds */
            double se = Ks > 0 ? sp[p] / (1 + sp[p] / Ks) : sp[p];
            double I = b + J * se + ext[(size_t)p * T + t]; int k = 0;
            for (int q = 0; q < n; q++) {
                int j = p * n + q;
                if (ref[j] > 0) { ref[j]--; continue; }
                V[j] += am * (I - V[j]) + nz * gr();
                if (V[j] >= 1.) { V[j] = 0.; ref[j] = rst; k++; }
            }
            sp[p] = sp[p] * ds + (double)k / n / ts * 1.0;          /* slow trace ~ pool rate (spikes/ms/neuron) */
            out[p] += k;
        }
    }
    free(ext); return 0;
}
