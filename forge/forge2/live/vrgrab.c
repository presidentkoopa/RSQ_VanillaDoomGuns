/* vrgrab.c: see vrgrab.h. Plain steps on arrays; doubles throughout; nothing allocated while solving.
 *
 * HOW IT CLOSES A HAND, in the order the code runs:
 *   1. The palm is moved out of the object if it is in it (never more than VRG_MOVE).
 *   2. Each of the four fingers closes as Forge 2's Hand.close does: its three joints turn together until one of its
 *      bones touches; the joints at and above the touch stop, the ones below carry on; a touch on the last bone stops all.
 *      A finger that starts inside is first laid out straight; one that is still inside is blocked.
 *   3. The thumb tries a few stances (swung across the palm by so much, turned about its own bone by so much) and from each
 *      comes down onto the object, or up from beside the palm, until it touches the object or a finger. The stance whose
 *      touch best faces the fingers' wins.
 *   4. It is a hold only if two of the things touching (bones or palm) press toward each other through the object.
 *   5. No hold: the hand is brought nearer, then turned 15 degrees each way about two of its axes, and 2 to 4 run again.
 *
 * "Touch" is measured with spheres that stand inside the hand's skin (hand.vrhand) against the object's distance grid
 * (<name>.vrgrid). A bone never jumps: each move is no bigger than the nearest sphere's clearance allows, so the last
 * move ends on the surface however the arithmetic rounds on the way. That is what lets a port match to a fraction of a
 * degree.
 */
#include "vrgrab.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXS    1536
#define NSEG    16                      /* 0 the palm, then 1 + finger * 3 + joint */
#define TOL     0.0003                  /* a sphere this near is touching: the bone stops */
#define TOUCH   0.0012                  /* a bone this near counts as touching when it is all over */
#define MARGIN  0.0009                  /* the spheres stand inside the skin; this stands them out again */
#define GIVE    0.0015                  /* the palm and the ball of the thumb may sink this far: flesh gives */
#define NEAR    0.004                   /* a bone whose whole ball is further off than this is not looked at sphere by sphere */
#define DEG     (3.14159265358979323846 / 180.0)
#define CONE    0.766044443118978       /* cos 40: how square to each other two touches must be to hold; skin on a hard thing slips past that */
#define PAD     0.006                   /* a touch is a patch of skin, not a point: two of them may be this far out of line and still face each other */

typedef struct
{
    int steps;
    double jpos[5][3][3], tip[5][3], jaxis[5][3][3], jrad[5][3], jframe[5][3][9];
    double tb_open[3], tb_swing[3], tb_roll[3];
    double flat[5][3];
    double palm[3];
    int ns, seg0[NSEG + 1];
    double sph[MAXS][4], caprad[5][3];
    double ball[NSEG][4];               /* a ball round each bone's spheres, worked out when the hand is read */
} Hand;

typedef struct
{
    int nx, ny, nz;
    double cell, inv, org[3], scale, bias, pad;
    unsigned char *d;
} Grid;

typedef struct
{
    const Grid *g;
    const Hand *h;
    double Hr[9], Ht[3];                /* hand -> object (for a left hand this has the turn-over in it) */
} Ctx;

/* ------------------------------------------------------------------------------------------------- small maths */
static void mul33(const double a[9], const double b[9], double o[9])
{
    double r[9];
    int i, j;
    for (i = 0; i < 3; ++i)
        for (j = 0; j < 3; ++j)
            r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
    memcpy(o, r, sizeof(r));
}

static void mulv(const double a[9], const double v[3], double o[3])
{
    const double x = v[0], y = v[1], z = v[2];
    o[0] = a[0] * x + a[1] * y + a[2] * z;
    o[1] = a[3] * x + a[4] * y + a[5] * z;
    o[2] = a[6] * x + a[7] * y + a[8] * z;
}

static void rot(const double ax[3], double ang, double o[9])
{
    const double c = cos(ang), s = sin(ang), t = 1 - c, x = ax[0], y = ax[1], z = ax[2];
    o[0] = t * x * x + c;     o[1] = t * x * y - s * z; o[2] = t * x * z + s * y;
    o[3] = t * x * y + s * z; o[4] = t * y * y + c;     o[5] = t * y * z - s * x;
    o[6] = t * x * z - s * y; o[7] = t * y * z + s * x; o[8] = t * z * z + c;
}

static double dist3(const double a[3], const double b[3])
{
    const double x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2];
    return sqrt(x * x + y * y + z * z);
}

/* MKP quat(), as VRealms' vr_handpose_math.h RowsToQuat has it: w >= 0 */
static void quat(const double r[9], double q[4])
{
    double x, y, z, w, s;
    const double t = r[0] + r[4] + r[8];
    if (t > 0) { s = sqrt(t + 1.0) * 2; w = 0.25 * s; x = (r[7] - r[5]) / s; y = (r[2] - r[6]) / s; z = (r[3] - r[1]) / s; }
    else if (r[0] > r[4] && r[0] > r[8]) { s = sqrt(1.0 + r[0] - r[4] - r[8]) * 2; w = (r[7] - r[5]) / s; x = 0.25 * s; y = (r[1] + r[3]) / s; z = (r[2] + r[6]) / s; }
    else if (r[4] > r[8]) { s = sqrt(1.0 + r[4] - r[0] - r[8]) * 2; w = (r[2] - r[6]) / s; x = (r[1] + r[3]) / s; y = 0.25 * s; z = (r[5] + r[7]) / s; }
    else { s = sqrt(1.0 + r[8] - r[0] - r[4]) * 2; w = (r[3] - r[1]) / s; x = (r[2] + r[6]) / s; y = (r[5] + r[7]) / s; z = 0.25 * s; }
    if (w < 0) { x = -x; y = -y; z = -z; w = -w; }
    q[0] = x; q[1] = y; q[2] = z; q[3] = w;
}

/* -------------------------------------------------------------------------------------------------- the object */
static double cellv(const Grid *g, int x, int y, int z)
{
    return g->d[((size_t)z * g->ny + y) * g->nx + x] * g->scale + g->bias;
}

/* Distance from the surface at a point of the object's space: the eight samples round it, blended. Off the grid it is a
 * floor (never more than the truth), which is all a closing finger needs. */
static double sdf(const Grid *g, const double p[3])
{
    double f[3], q[3], off = 0, c00, c01, c10, c11, v;
    int i[3], k;
    const int n[3] = { g->nx, g->ny, g->nz };
    for (k = 0; k < 3; ++k)
    {
        q[k] = (p[k] - g->org[k]) * g->inv;
        if (q[k] < 0) { off += q[k] * q[k]; q[k] = 0; }
        else if (q[k] > n[k] - 1) { off += (q[k] - (n[k] - 1)) * (q[k] - (n[k] - 1)); q[k] = n[k] - 1; }
        i[k] = (int)q[k];
        if (i[k] > n[k] - 2) i[k] = n[k] - 2;
        f[k] = q[k] - i[k];
    }
    c00 = cellv(g, i[0], i[1], i[2]) * (1 - f[0]) + cellv(g, i[0] + 1, i[1], i[2]) * f[0];
    c10 = cellv(g, i[0], i[1] + 1, i[2]) * (1 - f[0]) + cellv(g, i[0] + 1, i[1] + 1, i[2]) * f[0];
    c01 = cellv(g, i[0], i[1], i[2] + 1) * (1 - f[0]) + cellv(g, i[0] + 1, i[1], i[2] + 1) * f[0];
    c11 = cellv(g, i[0], i[1] + 1, i[2] + 1) * (1 - f[0]) + cellv(g, i[0] + 1, i[1] + 1, i[2] + 1) * f[0];
    v = (c00 * (1 - f[1]) + c10 * f[1]) * (1 - f[2]) + (c01 * (1 - f[1]) + c11 * f[1]) * f[2];
    if (off > 0)
    {
        const double e = sqrt(off) * g->cell;
        return (e + g->pad > v - e) ? e + g->pad : v - e;
    }
    return v;
}

static void grad(const Grid *g, const double p[3], double n[3])
{
    double a[3], b[3], l;
    int k;
    for (k = 0; k < 3; ++k)
    {
        memcpy(a, p, sizeof(a)); memcpy(b, p, sizeof(b));
        a[k] += g->cell; b[k] -= g->cell;
        n[k] = sdf(g, a) - sdf(g, b);
    }
    l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
    if (l < 1e-12) { n[0] = 0; n[1] = 0; n[2] = 1; return; }
    n[0] /= l; n[1] /= l; n[2] /= l;
}

double vrgrab_distance(const void *grid, const double p[3]) { return sdf((const Grid *)grid, p); }

/* --------------------------------------------------------------------------------------------------- the hand */
/* A finger's three bones for its steps: where each bone's own points go, hand space. tb: the thumb's base
 * (swing, open, roll) in degrees; only the thumb reads it. jo: where each joint is now. */
static void finger_pose(const Hand *h, int f, const double s[3], const double tb[3], double R[3][9], double t[3][3], double jo[3][3])
{
    double Rp[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }, tp[3] = { 0, 0, 0 }, T[9], B[9], C[9], v[3], w[3];
    int j, k;
    for (j = 0; j < 3; ++j)
    {
        const double *o = h->jpos[f][j];
        rot(h->jaxis[f][j], h->jrad[f][j] * s[j], T);
        if (f == 0 && j == 0)
        {
            rot(h->tb_open, tb[1] * DEG, B);
            rot(h->tb_swing, -tb[0] * DEG, C);
            mul33(B, C, B);
            rot(h->tb_roll, tb[2] * DEG, C);
            mul33(B, C, B);
            mul33(B, T, T);
        }
        mulv(Rp, o, v);
        for (k = 0; k < 3; ++k) jo[j][k] = v[k] + tp[k];        /* the joint itself does not move when it turns */
        mulv(T, o, v);
        for (k = 0; k < 3; ++k) v[k] = o[k] - v[k];
        mulv(Rp, v, w);
        for (k = 0; k < 3; ++k) tp[k] += w[k];
        mul33(Rp, T, Rp);
        memcpy(R[j], Rp, sizeof(Rp));
        memcpy(t[j], tp, sizeof(tp));
    }
}

static void to_object(const Ctx *c, const double ph[3], double po[3])
{
    mulv(c->Hr, ph, po);
    po[0] += c->Ht[0]; po[1] += c->Ht[1]; po[2] += c->Ht[2];
}

/* The other fingers, as the thumb feels them: a fat line along each bone. */
typedef struct { int n; double a[12][3], b[12][3], r[12]; } Caps;

static double cap_clear(const Caps *cp, const double p[3], double r)
{
    double best = 1e9;
    int i, k;
    for (i = 0; i < cp->n; ++i)
    {
        double ab[3], ap[3], u, d2 = 0, l2 = 0, dot = 0;
        for (k = 0; k < 3; ++k) { ab[k] = cp->b[i][k] - cp->a[i][k]; ap[k] = p[k] - cp->a[i][k]; l2 += ab[k] * ab[k]; dot += ab[k] * ap[k]; }
        u = l2 > 1e-18 ? dot / l2 : 0;
        if (u < 0) u = 0; else if (u > 1) u = 1;
        for (k = 0; k < 3; ++k) { const double e = ap[k] - u * ab[k]; d2 += e * e; }
        d2 = sqrt(d2) - cp->r[i] - r;
        if (d2 < best) best = d2;
    }
    return best;
}

/* One bone's spheres where (R, t) puts them. Returns the least clearance; *adv: how far the moving joints (nk of them at
 * jo, turning w radians for each unit of travel) may travel before any sphere could touch; *at: the nearest sphere, in
 * the object's space, and *rad its radius. give: clearance to add (flesh). caps: fingers in the way, or 0. */
static double scan(const Ctx *c, int seg, const double R[9], const double t[3], int nk, double jo[][3], const double *w,
                   double give, const Caps *caps, double *adv, double at[3], double *rad, int *by_cap)
{
    const Hand *h = c->h;
    double best = 1e9;
    int i, k;
    {
        /* The whole bone at once: nothing in its ball is nearer than the ball, and nothing in it moves faster than the
         * ball's far side. While that is well clear, it is all that has to be asked. */
        double ph[3], po[3], cl, v = 0;
        mulv(R, h->ball[seg], ph);
        ph[0] += t[0]; ph[1] += t[1]; ph[2] += t[2];
        to_object(c, ph, po);
        cl = sdf(c->g, po) - h->ball[seg][3] - MARGIN + give;
        if (caps)
        {
            const double cc = cap_clear(caps, ph, h->ball[seg][3]);
            if (cc > NEAR)
            {
                /* the fingers are well clear of this bone: they limit how far it may go, and need no closer look */
                if (adv)
                {
                    for (k = 0; k < nk; ++k) v += w[k] * (dist3(ph, jo[k]) + h->ball[seg][3]);
                    if (v > 1e-12 && cc / v < *adv) *adv = cc / v;
                    v = 0;
                }
                caps = 0;
            }
            else if (cc < cl) cl = cc;
        }
        if (cl > NEAR)
        {
            if (adv)
            {
                for (k = 0; k < nk; ++k) v += w[k] * (dist3(ph, jo[k]) + h->ball[seg][3]);
                if (v > 1e-12 && cl / v < *adv) *adv = cl / v;
            }
            if (at) memcpy(at, po, sizeof(po));
            if (rad) *rad = h->ball[seg][3];
            if (by_cap) *by_cap = 0;
            return cl;
        }
    }
    for (i = h->seg0[seg]; i < h->seg0[seg + 1]; ++i)
    {
        double ph[3], po[3], cl, v = 0;
        int cap = 0;
        mulv(R, h->sph[i], ph);
        ph[0] += t[0]; ph[1] += t[1]; ph[2] += t[2];
        to_object(c, ph, po);
        cl = sdf(c->g, po) - h->sph[i][3] - MARGIN + give;
        if (caps)
        {
            const double cc = cap_clear(caps, ph, h->sph[i][3]);
            if (cc < cl) { cl = cc; cap = 1; }
        }
        if (cl < best)
        {
            best = cl;
            if (at) memcpy(at, po, sizeof(po));
            if (rad) *rad = h->sph[i][3];
            if (by_cap) *by_cap = cap;
        }
        if (adv)
        {
            for (k = 0; k < nk; ++k) v += w[k] * (dist3(ph, jo[k]) + h->sph[i][3]);
            if (v > 1e-12 && cl / v < *adv) *adv = cl / v;
        }
    }
    return best;
}

/* ------------------------------------------------------------------------------------------- one finger closing */
/* How a finger curls. Forge 2's own way is all three joints together, and that is tried first. A fingertip then follows
 * one line through the air, and something small beside that line is missed (a key between finger and thumb). So a finger
 * that closed on nothing tries again leading with its knuckle, its last two joints following more slowly, and then with
 * its middle joint. Each number is how fast that joint goes. */
static const double CURL[4][3] = { { 1, 1, 1 }, { 1, 0.6, 0.2 }, { 1, 0.3, 0.1 }, { 0.6, 1, 0.7 } };

static int close_finger_as(const Ctx *c, int f, double s[3], const double rate[3]);

/* Returns -1 blocked (it is inside the object however it is laid), else a mask of the bones that touch. */
static int close_finger(const Ctx *c, int f, double s[3])
{
    double fist[3];
    int k, m = close_finger_as(c, f, s, CURL[0]);
    if (m != 0) return m;
    memcpy(fist, s, sizeof(fist));
    for (k = 1; k < 4; ++k)
    {
        m = close_finger_as(c, f, s, CURL[k]);
        if (m > 0) return m;
    }
    memcpy(s, fist, sizeof(fist));                              /* nothing to close on: the fist, out of the way */
    return 0;
}

static int close_finger_as(const Ctx *c, int f, double s[3], const double rate[3])
{
    const Hand *h = c->h;
    const double tb[3] = { 0, 0, 0 };
    double R[3][9], t[3][3], jo[3][3], cm[3];
    int stop[3] = { 0, 0, 0 }, j, k, it, mask = 0, lay;
    for (lay = 0; lay < 3; ++lay)                               /* open, half way to straight, straight */
    {
        double worst = 1e9;
        for (j = 0; j < 3; ++j) s[j] = h->flat[f][j] * 0.5 * lay;
        finger_pose(h, f, s, tb, R, t, jo);
        for (j = 0; j < 3; ++j)
        {
            cm[j] = scan(c, 1 + f * 3 + j, R[j], t[j], 0, jo, 0, 0, 0, 0, 0, 0, 0);
            if (cm[j] < worst) worst = cm[j];
        }
        if (worst > -TOL) break;
    }
    if (lay == 3) { s[0] = s[1] = s[2] = 0; return -1; }
    for (it = 0; it < 64; ++it)
    {
        double adv = 1e9, room = 1e9, w[3], mo[3][3], ds;
        int touch = -1, nk;
        finger_pose(h, f, s, tb, R, t, jo);
        for (j = 0; j < 3; ++j)
        {
            nk = 0;
            for (k = 0; k <= j; ++k)
                if (!stop[k]) { memcpy(mo[nk], jo[k], sizeof(mo[0])); w[nk++] = h->jrad[f][k] * rate[k]; }
            cm[j] = scan(c, 1 + f * 3 + j, R[j], t[j], nk, mo, w, 0, 0, nk ? &adv : 0, 0, 0, 0);
            if (cm[j] < TOL) touch = j;
        }
        if (touch >= 0)
        {
            mask |= 1 << touch;
            for (k = 0; k <= touch; ++k) stop[k] = 1;
            if (touch == 2) stop[0] = stop[1] = stop[2] = 1;
        }
        if (stop[0] && stop[1] && stop[2]) break;
        for (k = 0; k < 3; ++k)
            if (!stop[k] && (h->steps - s[k]) / rate[k] < room) room = (h->steps - s[k]) / rate[k];
        if (room <= 1e-9) break;
        ds = adv * 0.9;
        if (ds < 0.1) ds = 0.1;                                 /* a tenth of a step: about a fifth of a degree */
        if (ds > room) ds = room;
        for (k = 0; k < 3; ++k)
            if (!stop[k]) s[k] += ds * rate[k];
    }
    finger_pose(h, f, s, tb, R, t, jo);
    for (j = 0; j < 3; ++j)
        if (scan(c, 1 + f * 3 + j, R[j], t[j], 0, jo, 0, 0, 0, 0, 0, 0, 0) < TOUCH) mask |= 1 << j;
    return mask;
}

/* ---------------------------------------------------------------------------------------------------- the thumb */
typedef struct { double swing, roll, flex, from, to; } Stance;
static const Stance STANCE[] = {
    {  30, -25, 4, 80, -10 },       /* turned to face a fingertip: the pinch */
    {  45,   0, 4, 85, -10 },       /* across the palm and down: onto a handle, a cover, a ball */
    {  75,   0, 4, 85, -10 },
    { -45,   0, 2, -40, 60 },       /* from beside the palm and up: onto something too big to reach over */
    { -10,   0, 2, -40, 60 },
};
#define NSTANCE ((int)(sizeof(STANCE) / sizeof(STANCE[0])))

/* The least clearance of the thumb at one opening, and how far the opening may go on (degrees). */
static double thumb_scan(const Ctx *c, const Stance *st, double o, const Caps *caps, double *adv, int *seg, double at[3], double *rad, int *by_cap)
{
    const Hand *h = c->h;
    const double s[3] = { st->flex, st->flex, st->flex }, tb[3] = { st->swing, o, st->roll }, w[1] = { DEG };
    double R[3][9], t[3][3], jo[3][3], best = 1e9, a[3], r = 0;
    int j, cap = 0;
    finger_pose(h, 0, s, tb, R, t, jo);
    for (j = 0; j < 3; ++j)
    {
        const double cl = scan(c, 1 + j, R[j], t[j], 1, jo, w, j == 0 ? GIVE : 0, j ? caps : 0, adv, a, &r, &cap);
        if (cl < best)
        {
            best = cl;
            if (seg) *seg = j;
            if (at) memcpy(at, a, sizeof(a));
            if (rad) *rad = r;
            if (by_cap) *by_cap = cap;
        }
    }
    return best;
}

typedef struct { double p[3], n[3]; int seg; } Contact;

/* Returns 1 when the thumb touches the object. th: (flex, flex, flex), tb: its base. */
static int close_thumb(const Ctx *c, const Caps *caps, const double fn[3], int nfn, double th[3], double tb[3], Contact *ct)
{
    static const Stance REST = { 30, 0, 4, 25, 25 };
    double best = -1e9;
    int i, got = 0, last = -1;
    th[0] = th[1] = th[2] = REST.flex; tb[0] = REST.swing; tb[1] = REST.from; tb[2] = REST.roll;
    if (thumb_scan(c, &REST, REST.from, caps, 0, 0, 0, 0, 0) > -TOL) best = -0.9;   /* at rest, open: better than hanging in the air */
    for (i = 0; i < NSTANCE; ++i)
    {
        const Stance *st = &STANCE[i];
        const double sign = st->to > st->from ? 1.0 : -1.0;
        double o = st->from, cl, adv, at[3], rad = 0, score, n[3];
        int it, seg = 0, cap = 0, k, clear = 0;
        for (k = 0; k < 9; ++k)                                 /* find somewhere to start that is clear */
        {
            if (thumb_scan(c, st, o, caps, 0, 0, 0, 0, 0) > -TOL) { clear = 1; break; }
            o += 5 * sign;
        }
        if (!clear) continue;
        for (it = 0; it < 28; ++it)
        {
            double room = (st->to - o) * sign, d;
            adv = 1e9;
            cl = thumb_scan(c, st, o, caps, &adv, &seg, at, &rad, &cap);
            if (cl < TOL || room <= 1e-9) break;
            d = adv * 0.9;
            if (d < 0.25) d = 0.25;
            if (d > room) d = room;
            o += d * sign;
        }
        cl = thumb_scan(c, st, o, caps, 0, &seg, at, &rad, &cap);
        /* what it is worth: touching the object with its last bone, and facing the fingers' touches */
        score = -0.002 * fabs(st->swing - 30) - 0.5 * i * 1e-3;
        if (cl < TOUCH && !cap)
        {
            grad(c->g, at, n);
            score += 1.0 + (seg == 2 ? 1.0 : seg == 1 ? 0.4 : 0.0);
            if (nfn) score += -(n[0] * fn[0] + n[1] * fn[1] + n[2] * fn[2]);
        }
        else if (cl < TOUCH) score += 0.3;                      /* it rests on the fingers */
        else score -= 1.0;                                      /* it hangs in the air */
        if (score > best)
        {
            best = score;
            last = i;
            th[0] = th[1] = th[2] = st->flex;
            tb[0] = st->swing; tb[1] = o; tb[2] = st->roll;
            got = cl < TOUCH && !cap;
            if (got)
            {
                for (k = 0; k < 3; ++k) { ct->n[k] = n[k]; ct->p[k] = at[k] - n[k] * rad; }
                ct->seg = 1 + seg;
            }
        }
        if (last == i && got && seg == 2 && score > 2.85) break;        /* its last bone is on the object and squarely faces the fingers: good enough */
    }
    return best > -1e8 ? got : -1;                              /* -1: no stance at all is clear of the object */
}

/* ----------------------------------------------------------------------------------------------- the whole hand */
typedef struct
{
    double s[5][3], tb[3];
    int touch[5], palm, nct, blocked;
    Contact ct[2 * NSEG];
} Pose;

/* Where a bone touches. A bone lying on an edge touches at the edge, and the way the surface faces there says nothing of
 * the face its pad is on; so a second touch is kept, the one furthest along the bone from the first. */
static void add_contact(const Ctx *c, Pose *p, int seg, const double R[9], const double t[3])
{
    const Hand *h = c->h;
    double best = 1e9, far = 0.005, p1[3] = { 0, 0, 0 }, r1 = 0, p2[3] = { 0, 0, 0 }, r2 = 0;
    int i, k, two = 0;
    for (i = h->seg0[seg]; i < h->seg0[seg + 1]; ++i)
    {
        double ph[3], po[3];
        mulv(R, h->sph[i], ph);
        ph[0] += t[0]; ph[1] += t[1]; ph[2] += t[2];
        to_object(c, ph, po);
        ph[0] = sdf(c->g, po) - h->sph[i][3] - MARGIN;
        if (ph[0] < best) { best = ph[0]; memcpy(p1, po, sizeof(po)); r1 = h->sph[i][3]; }
    }
    if (best >= TOUCH) return;
    for (i = h->seg0[seg]; i < h->seg0[seg + 1]; ++i)
    {
        double ph[3], po[3];
        mulv(R, h->sph[i], ph);
        ph[0] += t[0]; ph[1] += t[1]; ph[2] += t[2];
        to_object(c, ph, po);
        if (sdf(c->g, po) - h->sph[i][3] - MARGIN < TOUCH + 0.002 && dist3(po, p1) > far)
        {
            far = dist3(po, p1); memcpy(p2, po, sizeof(po)); r2 = h->sph[i][3]; two = 1;
        }
    }
    for (i = 0; i <= two; ++i)
    {
        Contact *ct = &p->ct[p->nct++];
        const double *at = i ? p2 : p1;
        grad(c->g, at, ct->n);
        for (k = 0; k < 3; ++k) ct->p[k] = at[k] - ct->n[k] * (i ? r2 : r1);
        ct->seg = seg;
    }
}

/* Two touches that press toward each other through the object. */
static int pinched(const Pose *p)
{
    int a, b, k;
#ifdef VRG_DEBUG
    fprintf(stderr, "contacts %d blocked %d steps", p->nct, p->blocked);
    for (a = 0; a < 5; ++a) fprintf(stderr, " [%.1f %.1f %.1f]", p->s[a][0], p->s[a][1], p->s[a][2]);
    fprintf(stderr, " thumb base %.0f %.1f %.0f\n", p->tb[0], p->tb[1], p->tb[2]);
    for (a = 0; a < p->nct; ++a)
        fprintf(stderr, "  seg %2d at %+.4f %+.4f %+.4f facing %+.2f %+.2f %+.2f\n", p->ct[a].seg, p->ct[a].p[0], p->ct[a].p[1], p->ct[a].p[2], p->ct[a].n[0], p->ct[a].n[1], p->ct[a].n[2]);
#endif
    for (a = 0; a < p->nct; ++a)
        for (b = a + 1; b < p->nct; ++b)
        {
            if (p->ct[a].seg == p->ct[b].seg) continue;         /* two touches of one bone cannot squeeze */
            double u[3], l = 0, da = 0, db = 0, along = 0, side = 0, cut;
            for (k = 0; k < 3; ++k) { u[k] = p->ct[b].p[k] - p->ct[a].p[k]; along += u[k] * p->ct[a].n[k]; }
            for (k = 0; k < 3; ++k) { const double e = u[k] - along * p->ct[a].n[k]; side += e * e; }
            side = sqrt(side);
            cut = side > PAD ? (side - PAD) / side : 0;         /* take the patches' own width off how far out of line they are */
            for (k = 0; k < 3; ++k) { u[k] = along * p->ct[a].n[k] + (u[k] - along * p->ct[a].n[k]) * cut; l += u[k] * u[k]; }
            l = sqrt(l);
            if (l < 1e-5) continue;
            for (k = 0; k < 3; ++k) { da += p->ct[a].n[k] * u[k] / l; db += p->ct[b].n[k] * u[k] / l; }
            if (da < -CONE && db > CONE) return 1;
        }
    return 0;
}

/* Lying in the palm with the fingers round it: the palm touches, the thing is no thicker over the palm than a hand can
 * cup (8 cm), and three of the four fingers touch it a quarter of the way round from the palm or further AND at or past
 * its middle. Nothing squeezes; it cannot roll out. (The palm hold of Forge 2's hold.py, and its rule.) */
static int cradled(const Ctx *c, const Pose *p)
{
    double thick = 0, q[3];
    int a, b, f, k, n = 0;
    for (a = 0; a < p->nct; ++a)
        if (p->ct[a].seg == 0) break;
    if (a == p->nct) return 0;
    for (thick = c->g->cell; thick < 0.08; thick += c->g->cell)        /* in through it from the palm until out the other side */
    {
        for (k = 0; k < 3; ++k) q[k] = p->ct[a].p[k] - p->ct[a].n[k] * thick;
        if (sdf(c->g, q) > 0) break;
    }
    if (thick >= 0.08) return 0;
    for (f = 1; f < 5; ++f)
        for (b = 0; b < p->nct; ++b)
        {
            double dot = 0, deep = 0;
            if (p->ct[b].seg < 1 + f * 3 || p->ct[b].seg >= 4 + f * 3) continue;
            for (k = 0; k < 3; ++k) { dot += p->ct[a].n[k] * p->ct[b].n[k]; deep -= (p->ct[b].p[k] - p->ct[a].p[k]) * p->ct[a].n[k]; }
            if (dot <= 0.2 && deep >= 0.4 * thick) { ++n; break; }
        }
    return n >= 3;
}

static void close_hand(const Ctx *c, Pose *p)
{
    static const double I9[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }, Z3[3] = { 0, 0, 0 }, NOTB[3] = { 0, 0, 0 };
    const Hand *h = c->h;
    Caps caps;
    double R[3][9], t[3][3], jo[3][3], fn[3] = { 0, 0, 0 }, l;
    Contact tc;
    int f, j, k, first;
    memset(p, 0, sizeof(*p));
    caps.n = 0;
    add_contact(c, p, 0, I9, Z3);
    p->palm = p->nct != 0;
    for (f = 1; f < 5; ++f)
    {
        const int m = close_finger(c, f, p->s[f]);
        if (m < 0) { p->blocked = 1; continue; }
        p->touch[f] = m != 0;
        finger_pose(h, f, p->s[f], NOTB, R, t, jo);
        first = p->nct;
        for (j = 0; j < 3; ++j)
        {
            if (m & (1 << j)) add_contact(c, p, 1 + f * 3 + j, R[j], t[j]);
            if (f > 2) continue;                                /* the thumb can only reach the first two fingers */
            memcpy(caps.a[caps.n], jo[j], sizeof(jo[0]));
            if (j < 2) memcpy(caps.b[caps.n], jo[j + 1], sizeof(jo[0]));
            else { mulv(R[2], h->tip[f], caps.b[caps.n]); for (k = 0; k < 3; ++k) caps.b[caps.n][k] += t[2][k]; }
            caps.r[caps.n] = h->caprad[f][j];
            ++caps.n;
        }
        for (j = first; j < p->nct; ++j)
            for (k = 0; k < 3; ++k) fn[k] += p->ct[j].n[k];
    }
    l = sqrt(fn[0] * fn[0] + fn[1] * fn[1] + fn[2] * fn[2]);
    if (l > 1e-9) { fn[0] /= l; fn[1] /= l; fn[2] /= l; }
    k = close_thumb(c, &caps, fn, l > 1e-9, p->s[0], p->tb, &tc);
    if (k < 0) p->blocked = 1;
    else if (k)
    {
        p->touch[0] = 1;
        finger_pose(h, 0, p->s[0], p->tb, R, t, jo);
        for (j = 0; j < 3; ++j) add_contact(c, p, 1 + j, R[j], t[j]);
    }
}

/* ------------------------------------------------------------------------------------------------- moving seats */
static void invert_rigid(const double m[16], double Hr[9], double Ht[3])
{
    int i, j;
    for (i = 0; i < 3; ++i)
        for (j = 0; j < 3; ++j) Hr[i * 3 + j] = m[i * 4 + j];           /* the transpose of a column-major 3 x 3 */
    for (i = 0; i < 3; ++i) Ht[i] = -(Hr[i * 3] * m[12] + Hr[i * 3 + 1] * m[13] + Hr[i * 3 + 2] * m[14]);
}

/* Push the palm out of the object. Returns 0 when it cannot be done inside `budget` metres (which it spends). */
static int clear_palm(Ctx *c, double *budget)
{
    static const double I9[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }, Z3[3] = { 0, 0, 0 };
    static const double S0[3] = { 0, 0, 0 }, LAID[3] = { -30, -25, 0 };   /* the thumb laid back: its ball is part of the palm */
    double jo[3][3], R[3][9], t[3][3];
    int it, k;
    finger_pose(c->h, 0, S0, LAID, R, t, jo);
    for (it = 0; it < 12; ++it)
    {
        double at[3], a2[3], n[3], rad = 0, d;
        double cl = scan(c, 0, I9, Z3, 0, jo, 0, GIVE, 0, 0, at, &rad, 0);
        const double cb = scan(c, 1, R[0], t[0], 0, jo, 0, GIVE, 0, 0, a2, &rad, 0);
        if (cb < cl) { cl = cb; memcpy(at, a2, sizeof(a2)); }
        if (cl > -TOL) return 1;
        d = -cl + TOL * 0.5;
        if (d > *budget) return 0;
        grad(c->g, at, n);
        for (k = 0; k < 3; ++k) c->Ht[k] += n[k] * d;
        *budget -= d;
    }
    return 0;
}

/* A finger that is inside the object however it is laid: push the hand out until the fingers, laid straight, are clear.
 * Returns 0 when it cannot be done inside `budget` metres. */
static int clear_fingers(Ctx *c, double *budget)
{
    static const double NOTB[3] = { 0, 0, 0 };
    const Hand *h = c->h;
    double R[3][9], t[3][3], jo[3][3];
    int it, f, j, k;
    for (it = 0; it < 8; ++it)
    {
        double worst = 1e9, at[3], a[3], n[3], rad = 0, d;
        for (f = 1; f < 5; ++f)
        {
            finger_pose(h, f, h->flat[f], NOTB, R, t, jo);
            for (j = 0; j < 3; ++j)
            {
                const double cl = scan(c, 1 + f * 3 + j, R[j], t[j], 0, jo, 0, 0, 0, 0, a, &rad, 0);
                if (cl < worst) { worst = cl; memcpy(at, a, sizeof(a)); }
            }
        }
        if (worst > -TOL * 0.5) return 1;
        d = -worst + TOL * 0.5;
        if (d > *budget) return 0;
        grad(c->g, at, n);
        for (k = 0; k < 3; ++k) c->Ht[k] += n[k] * d;
        *budget -= d;
    }
    return 0;
}

static void turn_about_palm(Ctx *c, const double axis[3], double deg)
{
    double T[9], a[3], pc[3];
    int k;
    to_object(c, c->h->palm, pc);
    rot(axis, deg * DEG, T);
    mul33(c->Hr, T, c->Hr);
    mulv(c->Hr, c->h->palm, a);
    for (k = 0; k < 3; ++k) c->Ht[k] = pc[k] - a[k];
}

int vrgrab_solve_tries(const void *grid, const void *hand, const double seat[16], int left, int tries, VRGrab *out)
{
    static const double AX[2][3] = { { 0, 0, 1 }, { 1, 0, 0 } };
    static const int TURN[4][2] = { { 0, -1 }, { 1, 1 }, { 1, -1 }, { 0, 1 } };    /* which axis, which way: the likeliest first */
    const Hand *h = (const Hand *)hand;
    Ctx c, c0;
    Pose p, keep;
    double budget = VRG_MOVE, a[3], b[3], n[3], d;
    int tryi, k, f, j, ok = 0, why = VRG_NO_FAR, have = 0;

    memset(out, 0, sizeof(*out));
    c.g = (const Grid *)grid; c.h = h;
    invert_rigid(seat, c.Hr, c.Ht);
    if (left)
        for (k = 0; k < 3; ++k) c.Hr[k * 3 + 2] = -c.Hr[k * 3 + 2];     /* the right hand's Z is the left hand's -Z */
    c0 = c;
    memset(&keep, 0, sizeof(keep));

    if (tries < 1) tries = 1;
    if (tries > 6) tries = 6;
    for (tryi = 0; tryi < tries && !ok; ++tryi)
    {
        if (tryi >= 1)
        {
            /* nearer: the middle of the palm's face to within 8 mm of the surface, as far as the budget goes */
            c = c0; budget = VRG_MOVE;
            if (!clear_palm(&c, &budget)) break;
            to_object(&c, h->palm, a);
            d = sdf(c.g, a) - 0.008;
            if (d > budget) d = budget;
            if (d > 0)
            {
                grad(c.g, a, n);
                for (k = 0; k < 3; ++k) c.Ht[k] -= n[k] * d;
                budget -= d;
            }
            else if (tryi == 1) continue;                       /* it is as near as it gets already: go on to the turns */
            if (tryi >= 2) turn_about_palm(&c, AX[TURN[tryi - 2][0]], TURN[tryi - 2][1] * VRG_TURN);
        }
        if (!clear_palm(&c, &budget)) { if (tryi == 0) why = VRG_NO_INSIDE; continue; }
        close_hand(&c, &p);
        if (p.blocked && clear_fingers(&c, &budget)) close_hand(&c, &p);
        out->tries = tryi + 1;
        if (!have) { keep = p; have = 1; }
        if (p.blocked) { if (tryi == 0) why = VRG_NO_INSIDE; continue; }
        if (p.nct && tryi == 0) why = VRG_NO_GRIP;
        if (pinched(&p)) { ok = VRG_SQUEEZE; keep = p; }
        else if (cradled(&c, &p)) { ok = VRG_CRADLE; keep = p; }
        else if (tryi == 1 && !p.nct) break;                    /* brought as near as it may go and still nothing touches: turning will not help */
    }
    if (!ok) c = c0;

    /* what it found, as VRealms takes it */
    out->hold = ok != 0;
    out->kind = ok;
    out->why = ok ? VRG_NO_NONE : why;
    to_object(&c0, h->palm, a);
    to_object(&c, h->palm, b);
    out->moved = dist3(a, b);
    {
        double tr = 0;
        for (k = 0; k < 9; ++k) tr += c0.Hr[k] * c.Hr[k];
        tr = (tr - 1) / 2;
        out->turned = acos(tr > 1 ? 1 : tr < -1 ? -1 : tr) / DEG;
    }
    if (left)
        for (k = 0; k < 3; ++k) c.Hr[k * 3 + 2] = -c.Hr[k * 3 + 2];
    for (k = 0; k < 3; ++k)
        for (j = 0; j < 3; ++j) out->seat[k * 4 + j] = c.Hr[k * 3 + j];        /* the transpose, column-major */
    for (k = 0; k < 3; ++k) out->seat[12 + k] = -(c.Hr[k] * c.Ht[0] + c.Hr[3 + k] * c.Ht[1] + c.Hr[6 + k] * c.Ht[2]);
    out->seat[15] = 1;
    for (f = 0; f < 5; ++f)
        for (j = 0; j < 3; ++j) { out->q[f][j][3] = 1; }
    if (!ok) return 0;
    out->palm = keep.palm;
    for (k = 0; k < 3; ++k) out->thumb[k] = keep.tb[k];
    for (f = 0; f < 5; ++f)
    {
        out->touch[f] = keep.touch[f];
        for (j = 0; j < 3; ++j)
        {
            double T[9], B[9], C[9], F[9], Ft[9];
            out->steps[f][j] = keep.s[f][j];
            rot(h->jaxis[f][j], h->jrad[f][j] * keep.s[f][j], T);
            if (f == 0 && j == 0)
            {
                rot(h->tb_open, keep.tb[1] * DEG, B);
                rot(h->tb_swing, -keep.tb[0] * DEG, C);
                mul33(B, C, B);
                rot(h->tb_roll, keep.tb[2] * DEG, C);
                mul33(B, C, B);
                mul33(B, T, T);
            }
            memcpy(F, h->jframe[f][j], sizeof(F));
            for (k = 0; k < 9; ++k) Ft[k] = F[(k % 3) * 3 + k / 3];
            mul33(Ft, T, C);
            mul33(C, F, C);
            quat(C, out->q[f][j]);
            if (left) { out->q[f][j][0] = -out->q[f][j][0]; out->q[f][j][1] = -out->q[f][j][1]; }
        }
    }
    return 1;
}

int vrgrab_solve(const void *grid, const void *hand, const double seat[16], int left, VRGrab *out)
{
    return vrgrab_solve_tries(grid, hand, seat, left, VRG_TRIES, out);
}

/* ---------------------------------------------------------------------------------------------- reading the files */
void *vrgrab_hand_load(const char *path)
{
    FILE *fp = fopen(path, "r");
    Hand *h;
    char word[64];
    int f, j, k, v = 0, seg, last = -1;
    if (!fp) return 0;
    h = (Hand *)calloc(1, sizeof(Hand));
    if (fscanf(fp, "%63s %d", word, &v) != 2 || strcmp(word, "vrhand") || v != 1) { fclose(fp); free(h); return 0; }
    while (fscanf(fp, "%63s", word) == 1)
    {
        if (!strcmp(word, "steps")) { if (fscanf(fp, "%d", &h->steps) != 1) break; }
        else if (!strcmp(word, "palm")) { if (fscanf(fp, "%lf %lf %lf", &h->palm[0], &h->palm[1], &h->palm[2]) != 3) break; }
        else if (!strcmp(word, "thumbbase"))
        {
            for (k = 0; k < 3; ++k) if (fscanf(fp, "%lf", &h->tb_swing[k]) != 1) break;
            for (k = 0; k < 3; ++k) if (fscanf(fp, "%lf", &h->tb_open[k]) != 1) break;
            for (k = 0; k < 3; ++k) if (fscanf(fp, "%lf", &h->tb_roll[k]) != 1) break;
        }
        else if (!strcmp(word, "joint"))
        {
            if (fscanf(fp, "%d %d", &f, &j) != 2 || f < 0 || f > 4 || j < 0 || j > 2) break;
            for (k = 0; k < 3; ++k) if (fscanf(fp, "%lf", &h->jpos[f][j][k]) != 1) break;
            for (k = 0; k < 3; ++k) if (fscanf(fp, "%lf", &h->jaxis[f][j][k]) != 1) break;
            if (fscanf(fp, "%lf", &h->jrad[f][j]) != 1) break;
            for (k = 0; k < 9; ++k) if (fscanf(fp, "%lf", &h->jframe[f][j][k]) != 1) break;
        }
        else if (!strcmp(word, "tip")) { if (fscanf(fp, "%d", &f) != 1 || f < 0 || f > 4 || fscanf(fp, "%lf %lf %lf", &h->tip[f][0], &h->tip[f][1], &h->tip[f][2]) != 3) break; }
        else if (!strcmp(word, "flat")) { if (fscanf(fp, "%d", &f) != 1 || f < 0 || f > 4 || fscanf(fp, "%lf %lf %lf", &h->flat[f][0], &h->flat[f][1], &h->flat[f][2]) != 3) break; }
        else if (!strcmp(word, "sphere"))
        {
            if (h->ns >= MAXS || fscanf(fp, "%d", &seg) != 1 || seg < last || seg >= NSEG) break;
            if (fscanf(fp, "%lf %lf %lf %lf", &h->sph[h->ns][0], &h->sph[h->ns][1], &h->sph[h->ns][2], &h->sph[h->ns][3]) != 4) break;
            while (last < seg) h->seg0[++last] = h->ns;
            if (seg > 0 && h->sph[h->ns][3] > h->caprad[(seg - 1) / 3][(seg - 1) % 3]) h->caprad[(seg - 1) / 3][(seg - 1) % 3] = h->sph[h->ns][3];
            ++h->ns;
        }
        else if (word[0] == '/') { int ch; while ((ch = fgetc(fp)) != EOF && ch != '\n') { } }
        else break;
    }
    fclose(fp);
    while (last < NSEG) h->seg0[++last] = h->ns;
    if (!h->steps || !h->ns) { free(h); return 0; }
    for (seg = 0; seg < NSEG; ++seg)
    {
        const int a = h->seg0[seg], b = h->seg0[seg + 1];
        for (k = 0; k < 4; ++k) h->ball[seg][k] = 0;
        for (j = a; j < b; ++j)
            for (k = 0; k < 3; ++k) h->ball[seg][k] += h->sph[j][k] / (b - a);
        for (j = a; j < b; ++j)
        {
            const double d = dist3(h->ball[seg], h->sph[j]) + h->sph[j][3];
            if (d > h->ball[seg][3]) h->ball[seg][3] = d;
        }
    }
    return h;
}

void *vrgrab_grid_load(const char *path)
{
    FILE *fp = fopen(path, "rb");
    Grid *g;
    char word[64];
    int v = 0;
    size_t n;
    if (!fp) return 0;
    g = (Grid *)calloc(1, sizeof(Grid));
    if (fscanf(fp, "%63s %d", word, &v) != 2 || strcmp(word, "vrgrid") || v != 1) { fclose(fp); free(g); return 0; }
    while (fscanf(fp, "%63s", word) == 1 && strcmp(word, "data"))
    {
        int ok = 1;
        if (!strcmp(word, "cell")) ok = fscanf(fp, "%lf", &g->cell) == 1;
        else if (!strcmp(word, "origin")) ok = fscanf(fp, "%lf %lf %lf", &g->org[0], &g->org[1], &g->org[2]) == 3;
        else if (!strcmp(word, "size")) ok = fscanf(fp, "%d %d %d", &g->nx, &g->ny, &g->nz) == 3;
        else if (!strcmp(word, "value")) ok = fscanf(fp, "%lf %lf", &g->scale, &g->bias) == 2;
        else if (!strcmp(word, "pad")) ok = fscanf(fp, "%lf", &g->pad) == 1;
        else ok = 0;
        if (!ok) { fclose(fp); free(g); return 0; }
    }
    fgetc(fp);                                                  /* the one newline after "data" */
    n = (size_t)g->nx * g->ny * g->nz;
    g->d = (unsigned char *)malloc(n ? n : 1);
    if (g->nx < 2 || g->ny < 2 || g->nz < 2 || !g->d || fread(g->d, 1, n, fp) != n) { fclose(fp); free(g->d); free(g); return 0; }
    fclose(fp);
    g->inv = 1.0 / g->cell;
    return g;
}

void vrgrab_free(void *p) { free(p); }
