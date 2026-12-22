/* The robot's own clock, so that a slow machine cannot lose a pull of the trigger.   gcc -shared -fPIC -O2 clock.c -o clock.so -ldl
 *
 * The game believes drawing a frame takes no time: its clock moves only when its main thread sleeps (by as much as it asked for, without
 * sleeping) and by a hair each time it looks at the clock. So it runs at exactly the rate it was asked for, every frame is there, and a run
 * is the same however heavy the gun or busy the machine. i_timescale does nothing in this engine's VR loop: it was measured, 2026-12-22.
 * Other threads see the same clock and do not move it. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdatomic.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

static _Atomic long long passed;                              /* ns since the start, as the game sees it */
static long long began[2];
static int LOOK = 2000;                                       /* ns for a look at the clock: a loop that waits by looking gets there */
static int mine(void) { static __thread int m = -1; if (m < 0) m = syscall(SYS_gettid) == getpid(); return m; }
static long long now(int k)
{
	struct timespec t;
	syscall(SYS_clock_gettime, k ? CLOCK_REALTIME : CLOCK_MONOTONIC, &t);
	return t.tv_sec * 1000000000LL + t.tv_nsec;
}
__attribute__((constructor)) static void start(void) { began[0] = now(0); began[1] = now(1); }
static long long look(int k) { if (mine()) passed += LOOK; return began[k] + passed; }

int clock_gettime(clockid_t c, struct timespec *t)
{
	if (c != CLOCK_MONOTONIC && c != CLOCK_REALTIME && c != CLOCK_MONOTONIC_RAW && c != CLOCK_BOOTTIME && c != CLOCK_MONOTONIC_COARSE && c != CLOCK_REALTIME_COARSE)
		return syscall(SYS_clock_gettime, c, t);
	long long n = look(c == CLOCK_REALTIME || c == CLOCK_REALTIME_COARSE);
	t->tv_sec = n / 1000000000LL; t->tv_nsec = n % 1000000000LL;
	return 0;
}
int gettimeofday(struct timeval *t, void *z) { long long n = look(1); (void)z; t->tv_sec = n / 1000000000LL; t->tv_usec = n % 1000000000LL / 1000; return 0; }
time_t time(time_t *t) { time_t s = (began[1] + passed) / 1000000000LL; if (t) *t = s; return s; }
int nanosleep(const struct timespec *a, struct timespec *b)
{
	if (!mine()) return syscall(SYS_nanosleep, a, b);
	passed += a->tv_sec * 1000000000LL + a->tv_nsec;
	return 0;
}
int clock_nanosleep(clockid_t c, int how, const struct timespec *a, struct timespec *b)
{
	long long n = a->tv_sec * 1000000000LL + a->tv_nsec;
	if (how & TIMER_ABSTIME) n -= began[c == CLOCK_REALTIME] + passed;
	if (n <= 0) return 0;
	if (mine()) { passed += n; return 0; }
	struct timespec t = { n / 1000000000LL, n % 1000000000LL };
	return syscall(SYS_nanosleep, &t, b) ? errno : 0;
}
int usleep(useconds_t u) { struct timespec t = { u / 1000000, u % 1000000 * 1000L }; return nanosleep(&t, 0); }
