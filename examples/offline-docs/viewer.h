#pragma once
#include <webkit/webkit.h>

#define AURO_DOCS_URI "auro-docs://local/index.html"
#define AURO_DOCS_MAX_BYTES (256u * 1024u)

WebKitWebView *auro_docs_view_new(GBytes *html);
