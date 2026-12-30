#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <ps5/kernel.h>
#include "gen/files.h"
int sceKernelSendNotificationRequest(int, void *, size_t, int);
int sceUserServiceInitialize(void *);
int sceSystemServiceLaunchWebBrowser(const char *);
int sceAppInstUtilInitialize(void);
int sceAppInstUtilTerminate(void);
int sceAppInstUtilAppInstallAll(void *);
#define AUTOLOAD "/data/elnino_autoloader/autoload.elf"
static void say(const char *s) { write(1, s, strlen(s)); }
static void toast(const char *s) { static struct { char head[45], text[3075]; } r; memset(&r, 0, sizeof r); snprintf(r.text, sizeof r.text, "%s", s); sceKernelSendNotificationRequest(0, &r, sizeof r, 0); }
static int put(const char *path, const unsigned char *d, size_t n) {
  int f = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644); if (f < 0) return -1;
  while (n) { ssize_t w = write(f, d, n); if (w <= 0) { close(f); return -1; } d += w; n -= w; }
  return close(f);
}
static int install(void) {
  char b[160]; int e;
  if ((e = sceAppInstUtilInitialize())) { snprintf(b, sizeof b, "AppInstUtil init %08x\n", e); say(b); return -1; }
  mkdir("/user/app/" TID, 0755); mkdir("/user/app/" TID "/sce_sys", 0755);
  if (put("/user/app/" TID "/sce_sys/param.json", param_json, param_json_e - param_json) || put("/user/app/" TID "/sce_sys/icon0.png", icon0_png, icon0_png_e - icon0_png)) { say("could not write app files\n"); sceAppInstUtilTerminate(); return -1; }
  mkdir("/data/jbstable", 0755);
  if (put("/data/jbstable/notify.elf", note_elf, note_elf_e - note_elf) || put("/data/jbstable/test", (const unsigned char *)"1", 1)) { say("could not write the message file\n"); sceAppInstUtilTerminate(); return -1; }
  int (*dir)(const char *, const char *, void *) = 0; uint32_t h;
  if (!kernel_dynlib_handle(-1, "libSceAppInstUtil.sprx", &h)) dir = (void *)kernel_dynlib_resolve(-1, h, "Wudg3Xe3heE");
  e = dir ? dir(TID, "/user/app/", 0) : sceAppInstUtilAppInstallAll(0);
  snprintf(b, sizeof b, "install app: %08x (%s)\n", e, dir ? "title dir" : "all"); say(b);
  sceAppInstUtilTerminate(); return e;
}
static void sendall(int s, const void *v, size_t n) { const char *p = v; while (n) { ssize_t w = send(s, p, n, 0); if (w <= 0) return; p += w; n -= w; } }
static void reply(int s, int code, const char *type, const void *d, size_t n) {
  char h[256]; int k = snprintf(h, sizeof h, "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %zu\r\nCache-Control: no-cache\r\nConnection: close\r\n\r\n", code, code == 200 ? "OK" : "Error", type, n);
  sendall(s, h, k); sendall(s, d, n);
}
int main(void) {
  signal(SIGPIPE, SIG_IGN);
  int f = open(AUTOLOAD, O_RDONLY); unsigned char m[4] = {0};
  if (f < 0 || read(f, m, 4) != 4 || memcmp(m, "\177ELF", 4)) { say("STOP: " AUTOLOAD " is missing\nNANODONE"); return 1; }
  char b[256]; snprintf(b, sizeof b, "autoload.elf ok, %lld bytes\n", (long long)lseek(f, 0, SEEK_END)); say(b); close(f);
  int l = socket(AF_INET, SOCK_STREAM, 0), one = 1; setsockopt(l, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
  struct sockaddr_in a; memset(&a, 0, sizeof a); a.sin_family = AF_INET; a.sin_port = htons(PORT); a.sin_addr.s_addr = htonl(0x7f000001);
  if (bind(l, (void *)&a, sizeof a) || listen(l, 64)) { say("STOP: port is busy\nNANODONE"); return 1; }
  int p = 256; sceUserServiceInitialize(&p);
  snprintf(b, sizeof b, "http://127.0.0.1:%d/?v=" APPVER, PORT);
  if (sceSystemServiceLaunchWebBrowser(b)) { say("STOP: browser did not open\nNANODONE"); return 1; }
  struct pollfd q[33]; int n = 1, done = 0; q[0].fd = l; q[0].events = POLLIN;
  time_t end = time(0) + 65;
  while (!done && time(0) < end) {
    if (poll(q, n, 500) <= 0) continue;
    for (int i = n - 1; i > 0; i--) {
      if (!q[i].revents) continue;
      int s = q[i].fd; char r[4096]; ssize_t k = recv(s, r, sizeof r - 1, 0); q[i] = q[--n];
      if (k > 0) {
        r[k] = 0; char *u = strncmp(r, "GET /", 5) ? 0 : r + 4;
        if (u) { u[strcspn(u, " ?\r\n")] = 0; snprintf(b, sizeof b, "GET %.120s\n", u); say(b); }
        if (!u) reply(s, 405, "text/plain", "no", 2);
        else if (!strcmp(u, "/install")) { int e = install(); reply(s, e ? 500 : 200, "text/plain", e ? "failed" : "OK", e ? 6 : 2); done = 1; if (e) toast(APPNAME ": install failed"); }
        else { if (!strcmp(u, "/")) u = "/index.html"; int j; for (j = 0; j < NENTS && strcmp(u, ents[j].path); j++); if (j < NENTS) reply(s, 200, ents[j].type, ents[j].data, ents[j].end - ents[j].data); else reply(s, 404, "text/plain", "not found", 9); }
      }
      shutdown(s, SHUT_WR); close(s);
    }
    if ((q[0].revents & POLLIN) && n < 33) { int s = accept(l, 0, 0); if (s >= 0) { struct timeval t = {5, 0}; setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &t, sizeof t); setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &t, sizeof t); q[n].fd = s; q[n].events = POLLIN; q[n++].revents = 0; } }
  }
  if (!done) { say("STOP: time ran out\n"); toast(APPNAME ": install did not finish"); }
  int w = 0; if (done) for (; w < 12 && !access("/data/jbstable/test", F_OK); w++) usleep(500000);
  if (done) { int left = !unlink("/data/jbstable/test"); snprintf(b, sizeof b, "message started from the browser: %s\n", left ? "NO" : "yes"); say(b); if (left) toast(APPNAME " is installed"); }
  sleep(1); close(l); say("NANODONE"); return 0;
}
