#define _GNU_SOURCE
#include <stddef.h>
#include <stdint.h>

#if defined(__linux__) && defined(__GLIBC__)
#include <dlfcn.h>
#include <link.h>
#endif

enum loader_error {
    LOAD_FAILED = -1,
    MISSING_EXPORT = -2,
    ABI_MISMATCH = -3,
    INVALID_RESULT = -4,
    PLATFORM_UNSUPPORTED = -5,
};

#if defined(__linux__) && defined(__GLIBC__)
static void *own_symbol(void *library, const struct link_map *map, const char *name) {
    void *symbol = dlsym(library, name);
    Dl_info info;
    void *owner = NULL;
    if (!symbol || !dladdr1(symbol, &info, &owner, RTLD_DL_LINKMAP) || owner != map) {
        return NULL;
    }
    return symbol;
}
#endif

int32_t auro_native_format(const char *path, const uint8_t *input, size_t size,
                           uint8_t *out, size_t capacity) {
#if defined(__linux__) && defined(__GLIBC__)
    void *library = dlopen(path, RTLD_NOW | RTLD_LOCAL);
    if (!library) return LOAD_FAILED;
    // The CLI is short lived. Keep all loaded code mapped until process exit.
    struct link_map *map = NULL;
    if (dlinfo(library, RTLD_DI_LINKMAP, &map) != 0) return LOAD_FAILED;
    typedef uint32_t (*version_fn)(void);
    typedef int32_t (*format_fn)(const uint8_t *, size_t, uint8_t *, size_t);
    version_fn version = (version_fn)own_symbol(library, map, "auro_plugin_abi_version");
    if (!version) return MISSING_EXPORT;
    if (version() != 1) return ABI_MISMATCH;
    format_fn format = (format_fn)own_symbol(library, map, "auro_plugin_format_v1");
    if (!format) return MISSING_EXPORT;
    int32_t written = format(input, size, out, capacity);
    if (written <= 0 || (size_t)written > capacity) return INVALID_RESULT;
    return written;
#else
    (void)path;
    (void)input;
    (void)size;
    (void)out;
    (void)capacity;
    return PLATFORM_UNSUPPORTED;
#endif
}
