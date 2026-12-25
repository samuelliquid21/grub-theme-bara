#!/usr/bin/env bash
# Build BARA theme assets: fonts (.pf2) + optional procedural art.
# Usage: ./scripts/build.sh [--assets]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
THEME="$ROOT/bara"
FONTS="$ROOT/assets/fonts"
GEN_ASSETS=0

for arg in "$@"; do
    case "$arg" in
        --assets) GEN_ASSETS=1 ;;
        -h|--help)
            sed -n '2,4p' "$0"
            exit 0
            ;;
        *) echo "unknown argument: $arg" >&2; exit 2 ;;
    esac
done

if [[ $GEN_ASSETS -eq 1 ]]; then
    echo ":: generating art, icons, pixmaps, preview"
    python3 "$ROOT/scripts/build_assets.py"
fi

MKFONT=""
for c in grub2-mkfont grub-mkfont; do
    if command -v "$c" >/dev/null 2>&1; then MKFONT="$c"; break; fi
done

if [[ -n "$MKFONT" ]]; then
    echo ":: compiling fonts with $MKFONT"
    compile() {
        local name="$1" size="$2" src="$3" out="$4"
        "$MKFONT" -s "$size" -n "$name" -o "$THEME/$out" "$FONTS/$src" 2> >(grep -v '^WARNING: unsupported font feature parameters:' >&2)
        printf '   %-26s %s\n' "$out" "$name"
    }
    compile "Bara Mono 13" 13 "IBMPlexMono-Regular.ttf" "BaraMono13.pf2"
    compile "Bara Mono 14" 14 "IBMPlexMono-Regular.ttf" "BaraMono14.pf2"
    compile "Bara Mono 16" 16 "IBMPlexMono-Regular.ttf" "BaraMono16.pf2"
    compile "Bara Mono Medium 16" 16 "IBMPlexMono-Medium.ttf" "BaraMonoMedium16.pf2"
    compile "Bara Mono 22" 22 "IBMPlexMono-SemiBold.ttf" "BaraMono22.pf2"
    compile "Bara Title 70" 70 "IBMPlexSans-SemiBold.ttf" "BaraTitle70.pf2"
else
    echo "warning: grub2-mkfont not found; keeping existing .pf2 files" >&2
fi

echo ":: validating theme files"
python3 "$ROOT/scripts/validate_theme.py" "$THEME"
echo ":: done"
