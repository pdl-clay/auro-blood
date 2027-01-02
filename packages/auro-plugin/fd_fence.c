#if defined(__linux__)
#define _GNU_SOURCE
#include <limits.h>
#include <linux/close_range.h>
#include <sys/syscall.h>
#include <unistd.h>
#endif

int auro_plugin_fence_fds(void) {
#if defined(__linux__) && defined(SYS_close_range) && defined(CLOSE_RANGE_CLOEXEC)
    return syscall(SYS_close_range, 3u, UINT_MAX, CLOSE_RANGE_CLOEXEC) == 0 ? 0 : -1;
#else
    return -1;
#endif
}
