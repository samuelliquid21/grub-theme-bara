# Changelog

## v1.0.0 — 2026-12-25

Initial public release of **BARA — The Last Ember**, a GRUB 2 forest-fire awareness theme.

### Added

- Original 1920x1080 procedural artwork (`bara/background.png`) and design mockup (`preview.png`).
- Self-contained GRUB 2 theme `bara/`: terminal panel, boot menu, progress bar, scrollbar, timeout label and closing satire lines.
- 58 original charcoal-stamp icons in `bara/icons/` (plus 32px masters in `src/icons-32/`).
- 9-slice pixmaps: selected-item bar, terminal box, progress bar, scrollbar.
- 6 compiled IBM Plex `.pf2` fonts and font build script (`scripts/build.sh`).
- Asset generator (`scripts/build_assets.py`), validator (`scripts/validate_theme.py`) and sandbox QEMU/OVMF test (`scripts/test_qemu.sh`).
- `install.sh` / `uninstall.sh` for Fedora/RHEL, Debian/Ubuntu and Arch, with `--dry-run`, backups and state-based theme-line restore.
- Ventoy installer/uninstaller with `ventoy.json` merge and previous-theme state restore.
- Bilingual README (English + Indonesian), MIT licence, bundled IBM Plex OFL notice.

### Fixed

- GRUB theme parser rejected decimal percentages (`57.5%` caused `grub_strtoull: unrecognized number`). All theme percentages are now integers; validator rejects decimals.
- Theme now references fonts by their full GRUB names (for example `Bara Title 70 Regular 70`) instead of short family names, so GRUB stops falling back to the built-in font; validator now checks the `.pf2` `NAME` records.
- `test_qemu.sh` loads the six theme fonts explicitly before setting the theme, mirroring `grub-mkconfig` output.
- Progress bar no longer overlaps the countdown label; boot menu height shows seven entries.
- Build output hides known harmless `grub2-mkfont` warnings about unsupported IBM Plex font feature parameters.

### Verified

- Built and validated: 7 pixmap refs, 6 fonts, 58 icons.
- Booted and screenshotted in QEMU + OVMF (Fedora 44, GRUB 2.12, UEFI): with the six `.pf2` files loaded (the QEMU harness emits `loadfont` lines, matching what `grub-mkconfig` generates from theme-dir `.pf2` files), correct IBM Plex fonts render, all seven menu rows are visible, and the panel/countdown layout is clean.
- Installer dry-run on host; installer/uninstaller logic exercised in a temporary fake-root copy.
- Ventoy install, JSON merge, uninstall and theme-entry restore exercised in a temporary directory.

### Not verified in this environment

- Booting the installer-modified host GRUB (intentionally not done; sandbox only).
- Debian/Ubuntu/Arch in a live boot test.
- Physical Ventoy USB boot.
