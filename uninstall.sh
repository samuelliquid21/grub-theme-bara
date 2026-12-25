#!/usr/bin/env bash
# Uninstall the BARA GRUB 2 theme installed by install.sh.
# Usage: sudo ./uninstall.sh [--dry-run] [--no-update]
set -euo pipefail

DEFAULTS="/etc/default/grub"
STATE_DIR="/var/lib/bara-theme"
STATE_FILE="$STATE_DIR/state"
DRY_RUN=0
NO_UPDATE=0

usage() {
    cat <<'EOF'
Usage: sudo ./uninstall.sh [options]

Options:
  --dry-run     Show what would change; do not modify the system
  --no-update   Restore GRUB defaults but do not regenerate grub.cfg
  -h, --help    Show this help

Restores the GRUB_THEME line that existed before BARA was installed,
removes the BARA theme directory and regenerates grub.cfg.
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

if [[ $DRY_RUN -eq 0 && ${EUID:-$(id -u)} -ne 0 ]]; then
    echo "error: run as root: sudo ./uninstall.sh $*" >&2
    exit 1
fi

if [[ ! -f "$STATE_FILE" ]]; then
    echo "error: BARA installer state not found at $STATE_FILE; nothing to uninstall." >&2
    exit 1
fi

# shellcheck disable=SC1090
source "$STATE_FILE"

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

if [[ -z "${UPDATE_BIN:-}" || ! -x "${UPDATE_BIN:-}" ]]; then
    if [[ "${GRUB_CFG:-}" == /boot/grub2/* ]]; then
        UPDATE_BIN="$(pick_cmd grub2-mkconfig grub-mkconfig || true)"
    else
        UPDATE_BIN="$(pick_cmd update-grub grub-mkconfig || true)"
    fi
fi

CURRENT_LINE="$(grep -m1 '^[[:space:]]*GRUB_THEME=' "$DEFAULTS" || true)"
CURRENT_VALUE="$(printf '%s' "$CURRENT_LINE" | sed -E 's/^[[:space:]]*GRUB_THEME=//; s/^"//; s/"$//')"

if [[ "$CURRENT_VALUE" == "$THEME_FILE" ]]; then
    ACTIVE=1
elif printf '%s' "$CURRENT_VALUE" | grep -Fq -- "$DEST"; then
    echo "error: $DEFAULTS points inside $DEST but not to $THEME_FILE; fix it manually." >&2
    exit 1
else
    ACTIVE=0
fi

if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] uninstall BARA v${VERSION:-unknown}"
    echo "  theme dir     : $DEST"
    echo "  defaults file : $DEFAULTS"
    echo "  current theme : ${CURRENT_VALUE:-<none>}"
    if [[ $ACTIVE -eq 1 ]]; then
        echo "  restore line  : ${OLD_LINE:-<remove GRUB_THEME>}"
    else
        echo "  defaults      : leave untouched (currently points elsewhere)"
    fi
    echo "  grub.cfg      : $GRUB_CFG"
    if [[ $NO_UPDATE -eq 0 && $ACTIVE -eq 1 ]]; then
        if [[ -n "${UPDATE_BIN:-}" ]]; then
            echo "  update cmd    : $UPDATE_BIN $([[ "$(basename "$UPDATE_BIN")" == update-grub ]] && echo "" || echo "-o $GRUB_CFG")"
        else
            echo "  update cmd    : <not found; will skip and warn>"
        fi
    else
        echo "  update cmd    : skipped"
    fi
    echo "[dry-run] no files were changed"
    exit 0
fi

if [[ $ACTIVE -eq 1 ]]; then
    TMP="$(mktemp "${DEFAULTS}.bara.XXXXXX")"
    awk -v replacement="${OLD_LINE:-}" '
        /^[[:space:]]*GRUB_THEME=/ {
            if (!done && replacement != "") print replacement
            done = 1
            next
        }
        { print }
    ' "$DEFAULTS" > "$TMP"
    chmod --reference="$DEFAULTS" "$TMP" 2>/dev/null || true
    chown --reference="$DEFAULTS" "$TMP" 2>/dev/null || true
    mv -- "$TMP" "$DEFAULTS"
    echo ":: restored GRUB_THEME in $DEFAULTS"

    if [[ $NO_UPDATE -eq 0 ]]; then
        if [[ -z "${UPDATE_BIN:-}" ]]; then
            echo "warning: grub2-mkconfig/update-grub not found; regenerate ${GRUB_CFG:-grub.cfg} manually." >&2
        elif [[ "$(basename "$UPDATE_BIN")" == "update-grub" ]]; then
            "$UPDATE_BIN"
        else
            "$UPDATE_BIN" -o "$GRUB_CFG"
        fi
    else
        echo "note: --no-update set; regenerate ${GRUB_CFG:-grub.cfg} manually before rebooting."
    fi
else
    echo "note: $DEFAULTS does not point to BARA anymore; leaving it untouched."
fi

if [[ -n "${DEST:-}" && "$DEST" != "/" && -f "$DEST/.bara-theme" ]]; then
    rm -rf -- "$DEST"
    echo ":: removed $DEST"
elif [[ -d "${DEST:-}" ]]; then
    echo "warning: $DEST exists but has no BARA marker; not deleting it." >&2
fi

rm -f -- "$STATE_FILE"
rmdir -- "$STATE_DIR" 2>/dev/null || true
echo ":: BARA uninstalled"
