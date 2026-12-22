/* vrgrab: close a hand on an object from wherever the hand is. Forge 2's live solver, for VRealms.
 *
 * One file of plain C99 (vrgrab.c), no library but libm, nothing allocated while it solves. It compiles as C++ too.
 * Everything is in METRES and in VRealms' hand frame (vr_handpose_math.h HandFrameFromJoints): origin the grip socket,
 * X wrist to knuckles, Y out of the back of the hand, Z = X x Y. The hand data is a RIGHT hand; a left hand is the same
 * hand with its Z turned over, which vrgrab_solve does when `left` is set.
 *
 * The two files it reads are written by `python -m forge2.live`:
 *   hand.vrhand     the hand: joints, how each turns, and the spheres that stand for its skin
 *   <name>.vrgrid   one object: how far every point near it is from its surface
 */
#ifndef VRGRAB_H
#define VRGRAB_H
#ifdef __cplusplus
extern "C" {
#endif

enum { VRG_THUMB, VRG_INDEX, VRG_MIDDLE, VRG_RING, VRG_PINKY, VRG_FINGERS };     /* VRHandPose::FINGER_* */

typedef struct VRGrab
{
    int    hold;            /* 1: a clean hold. 0: nothing sensible in reach (the rest is then the open hand) */
    int    kind;            /* when hold is 1: VRG_SQUEEZE or VRG_CRADLE */
    int    why;             /* when hold is 0: VRG_NO_* */
    int    tries;           /* how many seats were tried */
    int    palm;            /* the palm touches */
    int    touch[5];        /* that finger touches the object */
    double seat[16];        /* object -> hand frame after any move, column-major, as `seat` in .vrhold */
    double moved;           /* how far the hand was moved from where it was given, metres (never over VRG_MOVE) */
    double turned;          /* and turned, degrees (never over VRG_TURN) */
    double q[5][3][4];      /* each joint's turn (x, y, z, w) from the open hand in its own bone frame, as `finger` in .vrhold */
    double steps[5][3];     /* the same as Forge 2 counts it: steps of each joint, 0 open .. 45 fist */
    double thumb[3];        /* the thumb's base: swung across the palm, opened from it, turned about its bone; degrees */
} VRGrab;

enum { VRG_SQUEEZE = 1, VRG_CRADLE = 2 };
/* SQUEEZE: two of the things touching press toward each other through the object. CRADLE: it lies in the palm with three
 * fingers round it; nothing squeezes, and it cannot roll out. */
enum { VRG_NO_NONE, VRG_NO_INSIDE, VRG_NO_FAR, VRG_NO_GRIP };
/* INSIDE: the hand is in the object deeper than it may be moved out. FAR: nothing touches. GRIP: things touch, but it is
 * neither squeezed nor cradled, so it would not be held. */

#define VRG_MOVE 0.02       /* metres the hand may be moved to find a hold */
#define VRG_TURN 15.0       /* degrees it may be turned */

void *vrgrab_hand_load(const char *path);          /* 0 when the file is missing or not a vrhand */
void *vrgrab_grid_load(const char *path);
void  vrgrab_free(void *p);

/* seat: object -> hand frame, column-major 4 x 4 (a rigid move), for the hand as it is tracked. left: 1 for a left hand.
 * Returns out->hold. */
int   vrgrab_solve(const void *grid, const void *hand, const double seat[16], int left, VRGrab *out);

/* The same, saying how many seats it may try before it gives up, 1 to 6: the hand as given; brought nearer; then nearer
 * and turned VRG_TURN degrees, four ways. Each seat costs about the same, and only a grab that finds no hold tries them
 * all. vrgrab_solve tries VRG_TRIES. */
#define VRG_TRIES 3
int   vrgrab_solve_tries(const void *grid, const void *hand, const double seat[16], int left, int tries, VRGrab *out);

/* How far a point (object space) is from the object's surface, metres; below 0 inside. */
double vrgrab_distance(const void *grid, const double p[3]);

#ifdef __cplusplus
}
#endif
#endif
