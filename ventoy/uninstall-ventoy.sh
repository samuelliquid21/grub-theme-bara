#!/usr/bin/env bash
# Remove BARA from a mounted Ventoy data partition and restore the previous
# /ventoy/ventoy.json theme entry saved by install-ventoy.sh.
# Usage: ./ventoy/uninstall-ventoy.sh [--dry-run] /path/to/mounted/ventoy/partition
set -euo pipefail

DRY_RUN=0
MOUNT=""

usage() {
    cat <<'EOF'
Usage: ./ventoy/uninstall-ventoy.sh [--dry-run] /path/to/ventoy-mount

Removes <mount>/ventoy/theme/bara and restores the theme entry that existed
before BARA was installed. Other ventoy.json settings are preserved.
EOF
}

for arg in "$@"; do
    case "$arg" in
        --dry-run) DRY_RUN=1 ;;
        -h|--help) usage; exit 0 ;;
        -*) echo "error: unknown option: $arg" >&2; usage >&2; exit 2 ;;
        *)
            if [[ -n "$MOUNT" ]]; then
                echo "error: only one mountpoint may be given" >&2
                exit 2
            fi
            MOUNT="$arg"
            ;;
    esac
done

[[ -n "$MOUNT" ]] || { usage >&2; exit 2; }
command -v python3 >/dev/null 2>&1 || { echo "error: python3 is required to edit ventoy.json" >&2; exit 1; }
[[ -d "$MOUNT" ]] || { echo "error: mountpoint not found: $MOUNT" >&2; exit 1; }
MOUNT_ABS="$(realpath -m -- "$MOUNT")"
[[ -d "$MOUNT_ABS/ventoy" ]] || { echo "error: $MOUNT_ABS/ventoy not found; is the Ventoy data partition mounted?" >&2; exit 1; }

DEST="$MOUNT_ABS/ventoy/theme/bara"
JSON="$MOUNT_ABS/ventoy/ventoy.json"
STATE="$DEST/.ventoy-state"

[[ -d "$DEST" ]] || { echo "error: BARA is not installed at $DEST" >&2; exit 1; }
if [[ ! -f "$DEST/.bara-theme" ]]; then
    echo "error: $DEST has no BARA marker; refusing to delete it" >&2
    exit 1
fi
if [[ -f "$JSON" ]]; then
    python3 - "$JSON" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    data = json.load(f)
if not isinstance(data, dict):
    raise SystemExit("error: ventoy.json root must be a JSON object")
PY
fi

if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] BARA Ventoy uninstall"
    echo "  would remove: $DEST"
    if [[ -f "$STATE" ]]; then
        echo "  would restore previous theme entry from: $STATE"
    else
        echo "  no state file; would remove BARA theme entry only"
    fi
    echo "  config       : $JSON"
    echo "[dry-run] no files were changed"
    exit 0
fi

if [[ -f "$JSON" ]]; then
    TMP_JSON="$(mktemp "${JSON}.bara.XXXXXX")"
    python3 - "$JSON" "$TMP_JSON" "$STATE" <<'PY'
import json, sys
cfg_path, out_path, state_path = sys.argv[1], sys.argv[2], sys.argv[3]
with open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)
if not isinstance(cfg, dict):
    raise SystemExit("ventoy.json root must be a JSON object")
prev = None
have_state = False
try:
    with open(state_path, encoding="utf-8") as f:
        prev = json.load(f)
    have_state = True
except FileNotFoundError:
    pass
except Exception:
    have_state = False
if have_state:
    if prev is None:
        cfg.pop("theme", None)
    else:
        cfg["theme"] = prev
else:
    theme = cfg.get("theme")
    if isinstance(theme, dict) and theme.get("file") == "/ventoy/theme/bara/theme.txt":
        cfg.pop("theme", None)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)
    f.write("\n")
PY
    chmod --reference="$JSON" "$TMP_JSON" 2>/dev/null || true
    mv -- "$TMP_JSON" "$JSON"
    echo ":: restored previous Ventoy theme entry in $JSON"
fi

rm -rf -- "$DEST"
echo ":: removed $DEST"
echo ":: BARA removed from Ventoy"
