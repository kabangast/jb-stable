#!/bin/bash
# Usage: PS5_PAYLOAD_SDK=/path/to/ps5-payload-sdk PYTHON=/path/to/python ./build.sh
# Python needs: pip install ziglang
set -e; cd "$(dirname "$0")"; PY="${PYTHON:-python3}"; P="$PS5_PAYLOAD_SDK"; [ -d "$P/target" ] || { echo "Set PS5_PAYLOAD_SDK"; exit 1; }
L="$("$PY" -c 'import os,ziglang;print(os.path.join(os.path.dirname(ziglang.__file__),"lib").replace(os.sep,"/"))')"
LDX="$P/elf_x86_64.x"; [ -f "$LDX" ] || LDX="$P/target/ldscripts/elf_x86_64.x"
elf() {
  local o="${1%.c}"
  "$PY" -m ziglang clang -target x86_64-sie-ps5 -nostdinc -isystem "$L/include" -isystem "$L/libc/include/generic-freebsd" \
    -isystem "$L/libc/include/x86_64-freebsd-none" -isystem "$P/target/include" -fvisibility-nodllstorageclass=default \
    -fno-stack-protector -fno-plt -femulated-tls -fPIC -O1 -Wall -Wno-format -c "$1" -o "$o.o"
  "$PY" -m ziglang ld.lld -m elf_x86_64 -pie -T "$LDX" --eh-frame-hdr -z max-page-size=0x4000 -mllvm -emulated-tls \
    -L "$P/target/lib" "$P/target/lib/crt1.o" "$o.o" -lc -lkernel_web -lSceLibcInternal $2 --hash-style=gnu -o "$o.elf"
  # Raises the SDK start code's highest accepted firmware from 14.22 to 14.40.
  "$PY" - "$o.elf" <<'PYEOF'
import sys
d = bytearray(open(sys.argv[1], 'rb').read()); p = bytes.fromhex('81fb00002214')
if d.count(p) == 1:
    i = d.find(p); d[i + 2:i + 6] = bytes.fromhex('00004014')
open(sys.argv[1], 'wb').write(d)
PYEOF
}
rm -f notify.elf; "$PY" tools/make.py >/dev/null; elf notify.c "-lSceNet -lSceNetCtl"
"$PY" tools/make.py; elf installer.c "--no-as-needed -lSceIpmi -lSceUserService -lSceSystemService -lSceAppInstUtil -lSceNet"
rm -f ./*.o; ls -l installer.elf
