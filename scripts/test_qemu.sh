#!/usr/bin/env bash
# Sandbox test: boot the BARA GRUB theme in QEMU/OVMF (no host GRUB changes!).
# Builds a temporary FAT ESP image with grub2-mkstandalone + theme, boots it,
# takes a real GRUB framebuffer screenshot via the QEMU monitor and quits.
#
# Usage: ./scripts/test_qemu.sh [seconds-to-wait] [output.png]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WAIT="${1:-12}"
OUT="${2:-$ROOT/docs/screenshots/qemu-test.png}"

for c in qemu-system-x86_64 grub2-mkstandalone mkfs.vfat mcopy mmd python3; do
    command -v "$c" >/dev/null 2>&1 || { echo "missing tool: $c" >&2; exit 1; }
done

OVMF_CODE=""
for f in /usr/share/edk2/ovmf/OVMF_CODE.fd /usr/share/OVMF/OVMF_CODE.fd; do
    [[ -f "$f" ]] && { OVMF_CODE="$f"; break; }
done
OVMF_VARS=""
for f in /usr/share/edk2/ovmf/OVMF_VARS.fd /usr/share/OVMF/OVMF_VARS.fd; do
    [[ -f "$f" ]] && { OVMF_VARS="$f"; break; }
done
[[ -n "$OVMF_CODE" && -n "$OVMF_VARS" ]] || { echo "OVMF firmware not found" >&2; exit 1; }

TMP="$(mktemp -d /tmp/bara-qemu.XXXXXX)"
QEMU_PID=""
cleanup() {
    if [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null; then
        kill "$QEMU_PID" 2>/dev/null || true
    fi
    if [[ "${KEEP_TMP:-0}" == "1" ]]; then
        echo "kept: $TMP"
    else
        rm -rf "$TMP"
    fi
}
trap cleanup EXIT

cat > "$TMP/grub.cfg" <<'EOF'
set timeout=60
set default=0
set gfxmode=1920x1080,1600x900,1280x720,auto
set gfxpayload=keep
insmod all_video
insmod gfxterm
insmod png
insmod part_gpt
insmod part_msdos
insmod fat
terminal_output gfxterm
search --no-floppy --file --set=root /bara/theme.txt
loadfont ($root)/bara/BaraMono13.pf2
loadfont ($root)/bara/BaraMono14.pf2
loadfont ($root)/bara/BaraMono16.pf2
loadfont ($root)/bara/BaraMonoMedium16.pf2
loadfont ($root)/bara/BaraMono22.pf2
loadfont ($root)/bara/BaraTitle70.pf2
set theme=($root)/bara/theme.txt
export theme

menuentry "Fedora Linux 44" --class fedora --class gnu-linux --class gnu --class os {
    echo "Booting Fedora Linux..."
    sleep 60
}
menuentry "Windows Boot Manager" --class windows --class os {
    echo "Booting Windows..."
    sleep 60
}
menuentry "CachyOS" --class cachyos --class gnu-linux --class os {
    echo "Booting CachyOS..."
    sleep 60
}
menuentry "Void Linux" --class void --class gnu-linux --class gnu --class os {
    echo "Booting Void Linux..."
    sleep 60
}
menuentry "NixOS" --class nixos --class gnu-linux --class os {
    echo "Booting NixOS..."
    sleep 60
}
menuentry "Arch Linux" --class arch --class gnu-linux --class gnu --class os {
    echo "Booting Arch Linux..."
    sleep 60
}
menuentry "Memory test (memtest86+)" --class memtest86+ --class os {
    echo "Booting memtest86+..."
    sleep 60
}
EOF

MODULES=""
for m in all_video boot cat configfile echo efi_gop efi_uga ext2 fat font gfxmenu gfxterm gfxterm_background gzio halt iso9660 jpeg keystatus loadenv loopback ls lvm mdraid09 mdraid1x minicmd normal part_apple part_gpt part_msdos part_loopback png raid reboot regexp search search_fs_file search_fs_uuid search_label serial sleep tar test test_blockarg true video vfat; do
    [[ -f "/usr/lib/grub/x86_64-efi/$m.mod" ]] && MODULES+="$m "
done
echo ":: building standalone GRUB EFI"
grub2-mkstandalone -O x86_64-efi -o "$TMP/BOOTX64.EFI" \
    --modules="$MODULES" "boot/grub/grub.cfg=$TMP/grub.cfg" >/dev/null

echo ":: building FAT ESP image"
truncate -s 64M "$TMP/esp.img"
mkfs.vfat -F 32 -n BARA "$TMP/esp.img" >/dev/null
mmd -i "$TMP/esp.img" ::/EFI ::/EFI/BOOT
mcopy -i "$TMP/esp.img" "$TMP/BOOTX64.EFI" ::/EFI/BOOT/BOOTX64.EFI
mcopy -i "$TMP/esp.img" -s "$ROOT/bara" ::/

cp "$OVMF_VARS" "$TMP/OVMF_VARS.fd"
ACCEL=()
[[ -w /dev/kvm ]] && ACCEL=(-enable-kvm -cpu host)

echo ":: booting QEMU (headless); screenshot in ${WAIT}s"
qemu-system-x86_64 \
    -machine q35 "${ACCEL[@]}" -m 512 -smp 2 \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$TMP/OVMF_VARS.fd" \
    -drive format=raw,file="$TMP/esp.img" \
    -vga std -display none -no-reboot \
    -monitor "unix:$TMP/mon.sock,server,nowait" \
    -serial "file:$TMP/serial.log" >"$TMP/qemu.log" 2>&1 &
QEMU_PID=$!

sleep "$WAIT"

python3 - "$TMP/mon.sock" "$TMP/shot.ppm" <<'PY'
import socket, sys, time
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
for _ in range(50):
    try:
        sock.connect(sys.argv[1])
        break
    except OSError:
        time.sleep(0.2)
else:
    raise SystemExit("could not connect to QEMU monitor")
time.sleep(0.4)
sock.sendall(f"screendump {sys.argv[2]}\n".encode())
time.sleep(1.5)
sock.sendall(b"quit\n")
time.sleep(0.4)
sock.close()
PY

wait "$QEMU_PID" 2>/dev/null || true
QEMU_PID=""

[[ -f "$TMP/shot.ppm" ]] || { echo "no screenshot produced (see $TMP/qemu.log)" >&2; KEEP_TMP=1; exit 1; }
mkdir -p "$(dirname "$OUT")"
if command -v magick >/dev/null 2>&1; then
    magick "$TMP/shot.ppm" "$OUT"
else
    python3 - "$TMP/shot.ppm" "$OUT" <<'PY'
import sys
from PIL import Image
Image.open(sys.argv[1]).save(sys.argv[2])
PY
fi
echo ":: screenshot saved: $OUT"
