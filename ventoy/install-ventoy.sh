#!/usr/bin/env bash
# Install BARA into the Ventoy data partition (mounted): /ventoy/theme/bara
# and merge theme settings into /ventoy/ventoy.json.
# Usage: ./ventoy/install-ventoy.sh [--dry-run] /path/to/mounted/ventoy/partition
set -euo pipefail

VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
THEME_SRC="$ROOT/bara"
DRY_RUN=0
MOUNT=""

usage() {
    cat <<'EOF'
Usage: ./ventoy/install-ventoy.sh [--dry-run] /path/to/ventoy-mount

Example (Fedora): sudo ./ventoy/install-ventoy.sh /run/media/$USER/Ventoy

Copies the BARA theme to <mount>/ventoy/theme/bara and updates
<mount>/ventoy/ventoy.json (keeps other Ventoy settings; original theme
entry is saved in <theme>/.ventoy-state and restored by uninstall-ventoy.sh).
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
command -v python3 >/dev/null 2>&1 || { echo "error: python3 is required to merge ventoy.json" >&2; exit 1; }
[[ -d "$MOUNT" ]] || { echo "error: mountpoint not found: $MOUNT" >&2; exit 1; }
MOUNT_ABS="$(realpath -m -- "$MOUNT")"
[[ -d "$MOUNT_ABS/ventoy" ]] || { echo "error: $MOUNT_ABS/ventoy not found; is the Ventoy data partition mounted?" >&2; exit 1; }

DEST="$MOUNT_ABS/ventoy/theme/bara"
JSON="$MOUNT_ABS/ventoy/ventoy.json"
SRC_REAL="$(realpath -m -- "$THEME_SRC")"
DEST_REAL="$(realpath -m -- "$DEST")"
if [[ "$SRC_REAL" == "$DEST_REAL" || "$SRC_REAL" == "$DEST_REAL/"* || "$DEST_REAL" == "$SRC_REAL/"* ]]; then
    echo "error: source and destination overlap; copy the project off the Ventoy partition first" >&2
    exit 1
fi

[[ -f "$THEME_SRC/theme.txt" ]] || { echo "error: theme source missing: $THEME_SRC/theme.txt" >&2; exit 1; }
if command -v python3 >/dev/null 2>&1 && [[ -f "$ROOT/scripts/validate_theme.py" ]]; then
    python3 "$ROOT/scripts/validate_theme.py" "$THEME_SRC" >/dev/null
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

PREV_STATE="$(python3 - "$DEST" "$JSON" <<'PY'
import json, os, sys
dest, cfg_path = sys.argv[1], sys.argv[2]
state_path = os.path.join(dest, ".ventoy-state")
prev = None
if os.path.isfile(state_path):
    try:
        with open(state_path, encoding="utf-8") as f:
            prev = json.load(f)
    except Exception:
        prev = None
elif os.path.isfile(cfg_path):
    try:
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
        if isinstance(cfg, dict):
            prev = cfg.get("theme")
    except Exception:
        prev = None
print(json.dumps(prev))
PY
)"

if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] BARA Ventoy install v$VERSION"
    echo "  mount     : $MOUNT_ABS"
    echo "  theme dir : $DEST"
    echo "  config    : $JSON"
    echo "  would set : theme.file=/ventoy/theme/bara/theme.txt, gfxmode=1920x1080, display_mode=GUI"
    echo "  previous theme entry to save: $PREV_STATE"
    echo "[dry-run] no files were changed"
    exit 0
fi

if [[ -f "$JSON" && ! -f "$JSON.bara-backup" ]]; then
    cp -a -- "$JSON" "$JSON.bara-backup"
fi

mkdir -p "$MOUNT_ABS/ventoy/theme"
NEW="$MOUNT_ABS/ventoy/theme/.bara-new.$$"
OLD="$MOUNT_ABS/ventoy/theme/.bara-old.$$"
rm -rf -- "$NEW" "$OLD"
mkdir -p "$NEW"
cp -a "$THEME_SRC/." "$NEW/"
printf 'bara-theme %s\n' "$VERSION" > "$NEW/.bara-theme"
printf '%s\n' "$PREV_STATE" > "$NEW/.ventoy-state"

if [[ -e "$DEST" ]]; then
    mv -- "$DEST" "$OLD"
fi
mv -- "$NEW" "$DEST"
rm -rf -- "$OLD"

TMP_JSON="$(mktemp "${JSON}.bara.XXXXXX")"
python3 - "$JSON" "$TMP_JSON" <<'PY'
import json, os, sys
cfg_path, out_path = sys.argv[1], sys.argv[2]
cfg = {}
if os.path.isfile(cfg_path):
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    if not isinstance(cfg, dict):
        raise SystemExit("ventoy.json root must be a JSON object")
theme = cfg.get("theme")
if not isinstance(theme, dict):
    theme = {}
theme["file"] = "/ventoy/theme/bara/theme.txt"
theme["gfxmode"] = "1920x1080"
theme["display_mode"] = "GUI"
theme["ventoy_left"] = "6%"
theme["ventoy_top"] = "92%"
theme["ventoy_color"] = "#ffb347"
theme["fonts"] = [
    "/ventoy/theme/bara/BaraMono13.pf2",
    "/ventoy/theme/bara/BaraMono14.pf2",
    "/ventoy/theme/bara/BaraMono16.pf2",
    "/ventoy/theme/bara/BaraMonoMedium16.pf2",
    "/ventoy/theme/bara/BaraMono22.pf2",
    "/ventoy/theme/bara/BaraTitle70.pf2",
]
cfg["theme"] = theme
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)
    f.write("\n")
PY
if [[ -f "$JSON" ]]; then
    chmod --reference="$JSON" "$TMP_JSON" 2>/dev/null || true
else
    chmod 644 "$TMP_JSON"
fi
mv -- "$TMP_JSON" "$JSON"

echo ":: BARA v$VERSION installed to Ventoy: $DEST"
echo "   config updated: $JSON"
echo "   safely unmount/eject the USB drive and boot it; choose BARA in the Ventoy theme."
