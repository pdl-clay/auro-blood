#include "viewer.h"

static void serve_document(WebKitURISchemeRequest *request, gpointer data) {
    if (g_strcmp0(webkit_uri_scheme_request_get_uri(request), AURO_DOCS_URI) != 0) {
        g_autoptr(GError) error = g_error_new_literal(G_IO_ERROR, G_IO_ERROR_NOT_FOUND, "Unknown help document");
        webkit_uri_scheme_request_finish_error(request, error);
        return;
    }
    GBytes *html = data;
    g_autoptr(GInputStream) stream = g_memory_input_stream_new_from_bytes(html);
    g_autoptr(WebKitURISchemeResponse) response = webkit_uri_scheme_response_new(stream, g_bytes_get_size(html));
    SoupMessageHeaders *headers = soup_message_headers_new(SOUP_MESSAGE_HEADERS_RESPONSE);
    soup_message_headers_append(headers, "Content-Security-Policy",
        "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; sandbox");
    webkit_uri_scheme_response_set_http_headers(response, headers);
    webkit_uri_scheme_response_set_status(response, 200, NULL);
    webkit_uri_scheme_response_set_content_type(response, "text/html; charset=utf-8");
    webkit_uri_scheme_request_finish_with_response(request, response);
}

static gboolean decide_policy(WebKitWebView *view, WebKitPolicyDecision *decision,
                              WebKitPolicyDecisionType type, gpointer data) {
    (void)view;
    (void)data;
    if (type == WEBKIT_POLICY_DECISION_TYPE_NAVIGATION_ACTION) {
        WebKitNavigationAction *action = webkit_navigation_policy_decision_get_navigation_action(
            WEBKIT_NAVIGATION_POLICY_DECISION(decision));
        WebKitURIRequest *request = webkit_navigation_action_get_request(action);
        if (g_strcmp0(webkit_uri_request_get_uri(request), AURO_DOCS_URI) == 0) return FALSE;
    } else if (type == WEBKIT_POLICY_DECISION_TYPE_RESPONSE) {
        WebKitResponsePolicyDecision *response = WEBKIT_RESPONSE_POLICY_DECISION(decision);
        WebKitURIRequest *request = webkit_response_policy_decision_get_request(response);
        if (g_strcmp0(webkit_uri_request_get_uri(request), AURO_DOCS_URI) == 0 &&
            webkit_response_policy_decision_is_mime_type_supported(response)) return FALSE;
    }
    webkit_policy_decision_ignore(decision);
    return TRUE;
}

static gboolean deny_permission(WebKitWebView *view, WebKitPermissionRequest *request, gpointer data) {
    (void)view;
    (void)data;
    webkit_permission_request_deny(request);
    return TRUE;
}

static void cancel_download(WebKitNetworkSession *session, WebKitDownload *download, gpointer data) {
    (void)session;
    (void)data;
    webkit_download_cancel(download);
}

static gboolean dismiss_context_menu(WebKitWebView *view, WebKitContextMenu *menu,
                                     WebKitHitTestResult *hit, gpointer data) {
    (void)view;
    (void)menu;
    (void)hit;
    (void)data;
    // The default menu offers browser actions such as opening or saving a link.
    return TRUE;
}

WebKitWebView *auro_docs_view_new(GBytes *html) {
    g_autoptr(WebKitWebContext) context = webkit_web_context_new();
    webkit_web_context_register_uri_scheme(context, "auro-docs", serve_document,
                                          g_bytes_ref(html), (GDestroyNotify)g_bytes_unref);
    g_autoptr(WebKitNetworkSession) session = webkit_network_session_new_ephemeral();
    g_signal_connect(session, "download-started", G_CALLBACK(cancel_download), NULL);
    g_autoptr(WebKitSettings) settings = webkit_settings_new_with_settings(
        "enable-javascript", FALSE,
        "enable-developer-extras", FALSE,
        "javascript-can-open-windows-automatically", FALSE,
        NULL);
    WebKitWebView *view = g_object_new(WEBKIT_TYPE_WEB_VIEW, "web-context", context,
                                      "network-session", session, "settings", settings, NULL);
    g_signal_connect(view, "decide-policy", G_CALLBACK(decide_policy), NULL);
    g_signal_connect(view, "permission-request", G_CALLBACK(deny_permission), NULL);
    g_signal_connect(view, "context-menu", G_CALLBACK(dismiss_context_menu), NULL);
    return view;
}
