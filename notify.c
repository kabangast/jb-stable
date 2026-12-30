/* Shows the PS5's own message when the jailbreak has finished. Started by the page through elfldr. */
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/sysctl.h>
#include "gen/files_ver.h"
int sceKernelSendNotificationRequest(int, void *, size_t, int);
int main(void) {
  static struct { char head[45], text[3075]; } r;
  unsigned v = 0; size_t n = sizeof v;
  if (!unlink("/data/jbstable/test")) snprintf(r.text, sizeof r.text, APPNAME " " APPVER " is installed"); /* the installer's check */
  else if (!sysctlbyname("kern.sdk_version", &v, &n, 0, 0) && v) snprintf(r.text, sizeof r.text, "Jailbreak successful\nPS5 %x.%02x - " APPNAME " " APPVER, v >> 24, v >> 16 & 255);
  else snprintf(r.text, sizeof r.text, "Jailbreak successful\n" APPNAME " " APPVER);
  sceKernelSendNotificationRequest(0, &r, sizeof r, 0);
  write(1, r.text, strlen(r.text)); write(1, "\nNANODONE", 9); return 0;
}
