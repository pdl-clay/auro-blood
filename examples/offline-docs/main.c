#include "viewer.h"
#include <stdio.h>

struct viewer_state {
    GMainLoop *loop;
    gboolean failed;
};

static gboolean close_window(GtkWindow *window, gpointer data) {
    (void)window;
    struct viewer_state *state = data;
    g_main_loop_quit(state->loop);
    return TRUE;
}

static void fail_viewer(struct viewer_state *state) {
    state->failed = TRUE;
    g_printerr("Could not render the offline help document.\n");
    g_main_loop_quit(state->loop);
}

static gboolean load_failed(WebKitWebView *view, WebKitLoadEvent event, const char *uri,
                            GError *error, gpointer data) {
    (void)view;
    (void)event;
    (void)error;
    if (g_strcmp0(uri, AURO_DOCS_URI) == 0) fail_viewer(data);
    return TRUE;
}

static void terminated(WebKitWebView *view, WebKitWebProcessTerminationReason reason, gpointer data) {
    (void)view;
    (void)reason;
    fail_viewer(data);
}

int main(void) {
    g_autofree char *input = g_malloc(AURO_DOCS_MAX_BYTES + 1);
    size_t size = fread(input, 1, AURO_DOCS_MAX_BYTES + 1, stdin);
    if (ferror(stdin) || size == 0 || size > AURO_DOCS_MAX_BYTES || !g_utf8_validate(input, size, NULL)) {
        g_printerr("Expected a UTF-8 HTML document of 1 to 262144 bytes on stdin.\n");
        return 1;
    }
    if (!gtk_init_check()) {
        g_printerr("Could not open a graphical session for the offline help viewer.\n");
        return 1;
    }
    g_autoptr(GBytes) html = g_bytes_new_take(g_steal_pointer(&input), size);
    g_autoptr(GMainLoop) loop = g_main_loop_new(NULL, FALSE);
    struct viewer_state state = { .loop = loop };
    GtkWindow *window = GTK_WINDOW(gtk_window_new());
    gtk_window_set_title(window, "Auro-Blood Help");
    gtk_window_set_default_size(window, 720, 640);
    WebKitWebView *view = auro_docs_view_new(html);
    gtk_window_set_child(window, GTK_WIDGET(view));
    g_signal_connect(window, "close-request", G_CALLBACK(close_window), &state);
    g_signal_connect(view, "load-failed", G_CALLBACK(load_failed), &state);
    g_signal_connect(view, "web-process-terminated", G_CALLBACK(terminated), &state);
    gtk_window_present(window);
    webkit_web_view_load_uri(view, AURO_DOCS_URI);
    g_main_loop_run(loop);
    gtk_window_destroy(window);
    return state.failed ? 1 : 0;
}
