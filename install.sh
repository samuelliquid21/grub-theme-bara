#!/usr/bin/env bash
# Install the BARA GRUB 2 theme on Fedora/RHEL, Debian/Ubuntu or Arch.
# Usage: sudo ./install.sh [--dry-run] [--no-update]
set -euo pipefail

VERSION="1.0.0"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$ROOT/bara"
DEFAULTS="/etc/default/grub"
STATE_DIR="/var/lib/bara-theme"
STATE_FILE="$STATE_DIR/state"
DRY_RUN=0
NO_UPDATE=0

usage() {
    cat <<'EOF'
Usage: sudo ./install.sh [options]

Options:
  --dry-run     Show what would change; do not modify the system
  --no-update   Edit GRUB defaults but do not regenerate grub.cfg
  -h, --help    Show this help

The installer only changes GRUB_THEME in /etc/default/grub, copies the
self-contained theme to the distro theme directory and regenerates grub.cfg.
A backup is kept at /etc/default/grub.bara-backup and grub.cfg.bara-backup.
EOF
}

for arg in "$@"; do
    case "$arg" in
        --dry-run) DRY_RUN=1 ;;
        --no-update) NO_UPDATE=1 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "error: unknown option: $arg" >&2; usage >&2; exit 2 ;;
    esac
done

[[ -f "$SRC/theme.txt" && -d "$SRC/icons" ]] || { echo "error: $SRC is not a valid theme" >&2; exit 1; }
if command -v python3 >/dev/null 2>&1; then
    python3 "$ROOT/scripts/validate_theme.py" "$SRC"
fi

if [[ $DRY_RUN -eq 0 && ${EUID:-$(id -u)} -ne 0 ]]; then
    echo "error: run as root: sudo ./install.sh $*" >&2
    exit 1
fi

pick_cmd() {
    local c d
    for c in "$@"; do
        if command -v "$c" >/dev/null 2>&1; then
            command -v "$c"
            return 0
        fi
        for d in /usr/sbin /sbin /usr/bin /bin; do
            if [[ -x "$d/$c" ]]; then
                echo "$d/$c"
                return 0
            fi
        done
    done
    return 1
}

THEMES_BASE=""
GRUB_CFG=""
UPDATE_BIN=""
if [[ -d /boot/grub2 ]]; then
    THEMES_BASE="/boot/grub2/themes"
    GRUB_CFG="/boot/grub2/grub.cfg"
    UPDATE_BIN="$(pick_cmd grub2-mkconfig grub-mkconfig || true)"
elif [[ -d /boot/grub ]]; then
    THEMES_BASE="/boot/grub/themes"
    GRUB_CFG="/boot/grub/grub.cfg"
    UPDATE_BIN="$(pick_cmd update-grub grub-mkconfig || true)"
else
    echo "error: no /boot/grub2 or /boot/grub directory found" >&2
    exit 1
fi

[[ -f "$DEFAULTS" ]] || { echo "error: $DEFAULTS not found" >&2; exit 1; }

DEST="$THEMES_BASE/bara"
THEME_FILE="$DEST/theme.txt"
NEW_LINE="GRUB_THEME=\"$THEME_FILE\""

CURRENT_LINE="$(grep -m1 '^[[:space:]]*GRUB_THEME=' "$DEFAULTS" || true)"
if [[ -f "$STATE_FILE" ]]; then
    PREV_OLD_LINE="$(bash -c 'source "$1"; printf "%s" "${OLD_LINE:-}"' _ "$STATE_FILE")"
else
    PREV_OLD_LINE="$CURRENT_LINE"
fi

warn_console=0
if grep -Eq '^[[:space:]]*GRUB_TERMINAL(_OUTPUT)?="?console"?' "$DEFAULTS"; then
    warn_console=1
fi

if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] BARA theme v$VERSION"
    echo "  source theme : $SRC"
    echo "  copy to      : $DEST"
    echo "  defaults file: $DEFAULTS"
    echo "  current line : ${CURRENT_LINE:-<none>}"
    echo "  new line     : $NEW_LINE"
    echo "  restore line : ${PREV_OLD_LINE:-<remove GRUB_THEME on uninstall>}"
    echo "  grub.cfg     : $GRUB_CFG"
    if [[ $NO_UPDATE -eq 0 ]]; then
        if [[ -n "$UPDATE_BIN" ]]; then
            echo "  update cmd   : $UPDATE_BIN $([[ "$(basename "$UPDATE_BIN")" == update-grub ]] && echo "" || echo "-o $GRUB_CFG")"
        else
            echo "  update cmd   : <not found; will skip and warn>"
        fi
    else
        echo "  update cmd   : skipped (--no-update)"
    fi
    echo "[dry-run] no files were changed"
    exit 0
fi

mkdir -p "$THEMES_BASE"
NEW_DEST="$THEMES_BASE/.bara-new.$$"
OLD_DEST="$THEMES_BASE/.bara-old.$$"
rm -rf -- "$NEW_DEST" "$OLD_DEST"
mkdir -p "$NEW_DEST"
cp -a "$SRC/." "$NEW_DEST/"
printf 'bara-theme %s\n' "$VERSION" > "$NEW_DEST/.bara-theme"

if [[ -e "$DEST" ]]; then
    mv -- "$DEST" "$OLD_DEST"
fi
mv -- "$NEW_DEST" "$DEST"
rm -rf -- "$OLD_DEST"

[[ -f "$DEFAULTS.bara-backup" ]] || cp -a -- "$DEFAULTS" "$DEFAULTS.bara-backup"
if [[ -f "$GRUB_CFG" && ! -f "$GRUB_CFG.bara-backup" ]]; then
    cp -a -- "$GRUB_CFG" "$GRUB_CFG.bara-backup" || true
fi

TMP="$(mktemp "${DEFAULTS}.bara.XXXXXX")"
awk -v replacement="$NEW_LINE" '
    /^[[:space:]]*GRUB_THEME=/ {
        if (!done) {
            print replacement
            done = 1
        }
        next
    }
    { print }
    END {
        if (!done) print replacement
    }
' "$DEFAULTS" > "$TMP"
chmod --reference="$DEFAULTS" "$TMP" 2>/dev/null || true
chown --reference="$DEFAULTS" "$TMP" 2>/dev/null || true
mv -- "$TMP" "$DEFAULTS"

mkdir -p "$STATE_DIR"
chmod 700 "$STATE_DIR"
{
    printf 'VERSION=%q\n' "$VERSION"
    printf 'DEST=%q\n' "$DEST"
    printf 'THEME_FILE=%q\n' "$THEME_FILE"
    printf 'DEFAULTS=%q\n' "$DEFAULTS"
    printf 'GRUB_CFG=%q\n' "$GRUB_CFG"
    printf 'UPDATE_BIN=%q\n' "$UPDATE_BIN"
    printf 'OLD_LINE=%q\n' "$PREV_OLD_LINE"
} > "$STATE_FILE"
chmod 600 "$STATE_FILE"

if [[ $warn_console -eq 1 ]]; then
    echo "warning: GRUB_TERMINAL/GRUB_TERMINAL_OUTPUT is set to console; graphical themes may not show." >&2
    echo "         Set GRUB_TERMINAL_OUTPUT=\"gfxterm\" in $DEFAULTS." >&2
fi

if [[ $NO_UPDATE -eq 0 ]]; then
    if [[ -z "$UPDATE_BIN" ]]; then
        echo "warning: grub2-mkconfig/update-grub not found; regenerate $GRUB_CFG manually." >&2
    elif [[ "$(basename "$UPDATE_BIN")" == "update-grub" ]]; then
        echo ":: updating GRUB config with $UPDATE_BIN"
        "$UPDATE_BIN"
    else
        echo ":: updating GRUB config: $UPDATE_BIN -o $GRUB_CFG"
        "$UPDATE_BIN" -o "$GRUB_CFG"
    fi
else
    echo "note: --no-update set; regenerate $GRUB_CFG manually before rebooting."
fi

echo ":: BARA v$VERSION installed"
echo "   theme : $THEME_FILE"
echo "   backup: $DEFAULTS.bara-backup"
echo "   reboot to see the new GRUB screen; uninstall with sudo ./uninstall.sh"
