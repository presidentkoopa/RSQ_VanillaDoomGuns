/* The hot part of forge2/hand.py's gun-grip solver: count skin cubes inside a weapon's cubes, and close a finger until they sink in.
 * The same steps as Hand.close and Grid.solid_at, so the answers are the same; hand.py runs without it (no compiler), only slower. */
#include <math.h>
#include <stdint.h>
typedef struct { const uint8_t *solid; int64_t n[3], lo[3]; double cell; int mirror; } F2Grid;

static int inside(const F2Grid *g, double x, double y, double z)
{
    if (g->mirror) y = -y;
    int64_t i = (int64_t)floor(x / g->cell) - g->lo[0], j = (int64_t)floor(y / g->cell) - g->lo[1], k = (int64_t)floor(z / g->cell) - g->lo[2];
    if (i < 0 || j < 0 || k < 0 || i >= g->n[0] || j >= g->n[1] || k >= g->n[2]) return 0;
    return g->solid[(i * g->n[1] + j) * g->n[2] + k];
}
/* how many of p (n x 3), turned by R and moved by t, are inside; stops once past `limit` */
int64_t f2_count(const F2Grid *g, const double *p, int64_t n, const double *R, const double *t, int64_t limit)
{
    int64_t c = 0;
    for (int64_t i = 0; i < n; i++, p += 3) {
        double x = R[0] * p[0] + R[1] * p[1] + R[2] * p[2] + t[0], y = R[3] * p[0] + R[4] * p[1] + R[5] * p[2] + t[1], z = R[6] * p[0] + R[7] * p[1] + R[8] * p[2] + t[2];
        if (inside(g, x, y, z) && ++c > limit) return c;
    }
    return c;
}
static void mul(const double *a, const double *b, double *o)
{
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) o[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
}
static void app(const double *a, const double *v, double *o)
{
    for (int i = 0; i < 3; i++) o[i] = a[i * 3] * v[0] + a[i * 3 + 1] * v[1] + a[i * 3 + 2] * v[2];
}
/* turns: 3 joints x (steps + 1) x 9. joint: 3 x 3. Which joints are sunk at these steps, as bits. */
static int sunk(const F2Grid *g, const double *const *skin, const int64_t *num, const double *turns, const double *joint, int steps, const double *R0, const double *t0,
                double soft, const int *at)
{
    double Rp[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1}, tp[3] = {0, 0, 0};
    int bad = 0;
    for (int j = 0; j < 3; j++) {
        const double *T = turns + ((int64_t)j * (steps + 1) + at[j]) * 9, *o = joint + j * 3;
        double a[3], d[3], q[3], R[9], RR[9], tt[3];
        app(T, o, a);
        for (int i = 0; i < 3; i++) d[i] = o[i] - a[i];
        app(Rp, d, q);
        for (int i = 0; i < 3; i++) tp[i] += q[i];
        mul(Rp, T, R);
        for (int i = 0; i < 9; i++) Rp[i] = R[i];
        mul(R0, Rp, RR);
        app(R0, tp, tt);
        for (int i = 0; i < 3; i++) tt[i] += t0[i];
        double most = soft * (double)num[j];
        if (most < 2) most = 2;
        if ((double)f2_count(g, skin[j], num[j], RR, tt, (int64_t)floor(most)) > most) bad |= 1 << j;
    }
    return bad;
}
/* 1 and the steps, and which segments touched; 0 when it starts inside */
int f2_close(const F2Grid *g, const double *const *skin, const int64_t *num, const double *turns, const double *joint, int steps, const double *R0, const double *t0,
             double soft, int *at, int *hit)
{
    int stop[3] = {0, 0, 0};
    at[0] = at[1] = at[2] = 0;
    *hit = 0;
    if (sunk(g, skin, num, turns, joint, steps, R0, t0, soft, at)) return 0;
    while (!(stop[0] && stop[1] && stop[2])) {
        int nxt[3], top = 0;
        for (int j = 0; j < 3; j++) { nxt[j] = stop[j] ? at[j] : at[j] + 1; if (nxt[j] > top) top = nxt[j]; }
        if (top > steps) break;
        int bad = sunk(g, skin, num, turns, joint, steps, R0, t0, soft, nxt);
        if (bad) {
            int m = bad & 4 ? 2 : bad & 2 ? 1 : 0;
            *hit |= bad;
            for (int j = 0; j <= m; j++) stop[j] = 1;
            continue;
        }
        for (int j = 0; j < 3; j++) at[j] = nxt[j];
    }
    return 1;
}
