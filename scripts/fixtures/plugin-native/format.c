#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

#ifndef PLUGIN_VERSION
#define PLUGIN_VERSION 1
#endif

uint32_t auro_plugin_abi_version(void) {
    return PLUGIN_VERSION;
}

#ifndef OMIT_FORMAT
int32_t auro_plugin_format_v1(const uint8_t *input, size_t size, uint8_t *out, size_t capacity) {
    (void)input;
    (void)size;
    (void)out;
    (void)capacity;
#if PLUGIN_VERSION != 1
    _Exit(77);
#elif defined(BAD_UTF8)
    out[0] = 255;
    return 1;
#elif defined(TOO_LONG)
    return (int32_t)capacity + 1;
#elif defined(ZERO_RESULT)
    return 0;
#else
    out[0] = 'x';
    return 1;
#endif
}
#endif
