#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static void result(const char *text) {
    printf("{\"version\":1,\"kind\":\"result\",\"text\":\"%s\"}\n", text);
    fflush(stdout);
}

int main(void) {
    char response[8193];
    puts("{\"version\":1,\"kind\":\"request\",\"id\":1,\"method\":\"log.input\"}");
    fflush(stdout);
    if (!fgets(response, sizeof response, stdin)) return 2;
    if (strstr(response, "\"malformed\"")) { puts("not JSON"); return 0; }
    if (strstr(response, "\"oversized\"")) {
        fputs("{\"version\":1,\"kind\":\"result\",\"text\":\"", stdout);
        for (int i = 0; i < 9000; ++i) putchar('x');
        fputs("\"}\n", stdout);
        return 0;
    }
    if (strstr(response, "\"timeout\"")) { sleep(10); return 0; }
    if (strstr(response, "\"nonzero\"")) { result("not a success"); return 3; }
    if (strstr(response, "\"trailing\"")) { result("not a success"); puts("extra"); return 0; }
    if (strstr(response, "\"control\"")) { result("\\u001b[2J"); return 0; }
    if (strstr(response, "\"bidi\"")) { result("visible\\u202ereordered"); return 0; }
    if (strstr(response, "\"line_sep\"")) { result("visible\\u2028hidden"); return 0; }
    if (strstr(response, "\"too_many\"")) {
        for (int i = 2; i <= 9; ++i) {
            printf("{\"version\":1,\"kind\":\"request\",\"id\":%d,\"method\":\"log.input\"}\n", i);
            fflush(stdout);
            if (!fgets(response, sizeof response, stdin)) return 2;
        }
        result("too many requests accepted");
        return 0;
    }

    const char *port = strstr(response, "\"network:");
    if (port) {
        struct sockaddr_in target = {
            .sin_family = AF_INET,
            .sin_port = htons((unsigned short)strtoul(port + 9, NULL, 10)),
            .sin_addr.s_addr = htonl(INADDR_LOOPBACK),
        };
        int socket_fd = socket(AF_INET, SOCK_STREAM, 0);
        if (socket_fd < 0) return 10;
        if (connect(socket_fd, (struct sockaddr *)&target, sizeof target) == 0) return 11;
        if (errno != ECONNREFUSED && errno != ENETUNREACH && errno != EHOSTUNREACH) return 12;
        close(socket_fd);
        result("host network unreachable");
        return 0;
    }

    char *path = strstr(response, "/tmp/auro-plugin-rpc.");
    if (!path) return 4;
    char *end = strchr(path, '"');
    if (!end) return 5;
    *end = '\0';
    int fd = open(path, O_WRONLY | O_APPEND);
    if (fd >= 0) {
        const char marker[] = "plugin ran outside the sandbox\n";
        if (write(fd, marker, sizeof marker - 1) < 0) return 6;
        close(fd);
        return 6;
    }
    if (open(path, O_RDONLY) >= 0 || errno != ENOENT) return 7;
    if (fcntl(9, F_GETFD) != -1 || errno != EBADF || getenv("AURO_TEST_SECRET")) return 8;
    puts("{\"version\":1,\"kind\":\"request\",\"id\":2,\"method\":\"fs.read\"}");
    fflush(stdout);
    if (!fgets(response, sizeof response, stdin) || !strstr(response, "\"permission_denied\"")) return 9;
    result("file, descriptor, and environment blocked; RPC denied");
}
