#define _GNU_SOURCE
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

#if defined(__linux__) && defined(__GLIBC__)
#include <dlfcn.h>
#include <link.h>
#endif

#if defined(_WIN32)
#include <windows.h>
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

#if defined(_WIN32)
// Blood passes UTF-8 args; LoadLibraryW preserves non-ASCII paths.
static wchar_t *utf8_to_wide(const char *text) {
    int units = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, text, -1, NULL, 0);
    if (units <= 0) return NULL;
    wchar_t *wide = (wchar_t *)malloc((size_t)units * sizeof(wchar_t));
    if (!wide) return NULL;
    if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, text, -1, wide, units) <= 0) {
        free(wide);
        return NULL;
    }
    return wide;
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
#elif defined(_WIN32)
    wchar_t *wide = utf8_to_wide(path);
    if (!wide) return LOAD_FAILED;
    HMODULE library = LoadLibraryW(wide);
    DWORD last_error = (DWORD)GetLastError();
    free(wide);
    if (!library) {
        // A wrong-architecture or corrupt PE image is an ABI-level rejection.
        if (last_error == ERROR_BAD_EXE_FORMAT) return ABI_MISMATCH;
        return LOAD_FAILED;
    }
    // Keep the HMODULE mapped until process exit (no FreeLibrary), matching
    // the Linux dlopen/never-dlclose .rodata retention invariant.
    typedef uint32_t (*version_fn)(void);
    typedef int32_t (*format_fn)(const uint8_t *, size_t, uint8_t *, size_t);
    // GetProcAddress searches only this module, so a dependency cannot satisfy
    // a missing export (unlike POSIX dlsym's global scope).
    version_fn version = (version_fn)(void *)GetProcAddress(library, "auro_plugin_abi_version");
    if (!version) return MISSING_EXPORT;
    if (version() != 1) return ABI_MISMATCH;
    format_fn format = (format_fn)(void *)GetProcAddress(library, "auro_plugin_format_v1");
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
