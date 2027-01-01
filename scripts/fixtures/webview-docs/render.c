#include "viewer.h"
#include <stdio.h>
#include <string.h>

struct probe {
    GMainLoop *loop;
    WebKitWebView *view;
    const char *remote;
    const char *output;
    gboolean loaded;
    gboolean capturing;
    gboolean passed;
};

static gboolean check_navigation(gpointer data) {
    struct probe *probe = data;
    probe->passed = g_strcmp0(webkit_web_view_get_uri(probe->view), AURO_DOCS_URI) == 0;
    g_main_loop_quit(probe->loop);
    return G_SOURCE_REMOVE;
}

static void captured(GObject *source, GAsyncResult *result, gpointer data) {
    struct probe *probe = data;
    g_autoptr(GError) error = NULL;
    g_autoptr(GdkTexture) image = webkit_web_view_get_snapshot_finish(WEBKIT_WEB_VIEW(source), result, &error);
    if (!image || gdk_texture_get_width(image) < 100 || !gdk_texture_save_to_png(image, probe->output)) {
        g_printerr("Could not capture the rendered document.\n");
        g_main_loop_quit(probe->loop);
        return;
    }
    webkit_web_view_load_uri(probe->view, probe->remote);
    g_timeout_add(500, check_navigation, probe);
}

static void capture_document(struct probe *probe) {
    WebKitWebView *view = probe->view;
    if (!probe->loaded || probe->capturing || !webkit_web_view_get_title(view)) return;
    probe->capturing = TRUE;
    if (g_strcmp0(webkit_web_view_get_title(view), "Auro-Blood Help") != 0 ||
        g_strcmp0(webkit_web_view_get_uri(view), AURO_DOCS_URI) != 0) {
        g_printerr("Unexpected rendered document: URI=%s title=%s\n",
                   webkit_web_view_get_uri(view), webkit_web_view_get_title(view));
        g_main_loop_quit(probe->loop);
        return;
    }
    webkit_web_view_get_snapshot(view, WEBKIT_SNAPSHOT_REGION_VISIBLE, WEBKIT_SNAPSHOT_OPTIONS_NONE,
                                 NULL, captured, probe);
}

static void loaded(WebKitWebView *view, WebKitLoadEvent event, gpointer data) {
    (void)view;
    struct probe *probe = data;
    if (event != WEBKIT_LOAD_FINISHED || probe->loaded) return;
    probe->loaded = TRUE;
    capture_document(probe);
}

static void title_changed(WebKitWebView *view, GParamSpec *property, gpointer data) {
    (void)view;
    (void)property;
    capture_document(data);
}

static gboolean failed(WebKitWebView *view, WebKitLoadEvent event, const char *uri,
                       GError *error, gpointer data) {
    (void)view;
    (void)event;
    struct probe *probe = data;
    if (!probe->loaded) {
        g_printerr("Unable to load %s: %s\n", uri, error->message);
        g_main_loop_quit(probe->loop);
    }
    return TRUE;
}

int main(int argc, char **argv) {
    if (argc != 3 || !gtk_init_check()) return 1;
    g_autofree char *document = g_malloc(AURO_DOCS_MAX_BYTES + 1);
    size_t size = fread(document, 1, AURO_DOCS_MAX_BYTES + 1, stdin);
    if (size == 0 || size > AURO_DOCS_MAX_BYTES || ferror(stdin)) return 1;
    document[size] = '\0';
    g_autofree char *html = g_strdup_printf(
        "%s<img alt='' hidden src='%s'>"
        "<script>document.title = 'Unexpected script execution'</script>", document, argv[1]);
    g_autoptr(GBytes) bytes = g_bytes_new_static(html, strlen(html));
    g_autoptr(GMainLoop) loop = g_main_loop_new(NULL, FALSE);
    WebKitWebView *view = auro_docs_view_new(bytes);
    if (!webkit_network_session_is_ephemeral(webkit_web_view_get_network_session(view))) {
        g_printerr("Expected an ephemeral WebKit network session.\n");
        return 1;
    }
    struct probe probe = { .loop = loop, .view = view, .remote = argv[1], .output = argv[2] };
    GtkWindow *window = GTK_WINDOW(gtk_window_new());
    gtk_window_set_default_size(window, 680, 520);
    gtk_window_set_child(window, GTK_WIDGET(view));
    g_signal_connect(view, "load-changed", G_CALLBACK(loaded), &probe);
    g_signal_connect(view, "notify::title", G_CALLBACK(title_changed), &probe);
    g_signal_connect(view, "load-failed", G_CALLBACK(failed), &probe);
    gtk_window_present(window);
    webkit_web_view_load_uri(view, AURO_DOCS_URI);
    g_main_loop_run(loop);
    gtk_window_destroy(window);
    if (!probe.passed) g_printerr("Expected the private help URI after blocked navigation.\n");
    return probe.passed ? 0 : 1;
}
