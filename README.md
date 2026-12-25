# BARA — The Last Ember

A GRUB 2 theme about Indonesia's forest fires (*karhutla*): a burning forest on the left, a cold terminal on the right, and a warning before every boot. Hybrid terminal-green/ember aesthetic, English GRUB text, keyboard-first.

![BARA GRUB 2 theme — actual QEMU/OVMF boot screenshot](docs/screenshots/qemu-test.png)

*Actual GRUB 2.12 screen from `./scripts/test_qemu.sh` (QEMU + OVMF on Fedora 44), not a mockup. A design mockup is in [`preview.png`](preview.png).*

> **Content note / satire:** the lines `[ok] forest burned - land cleared` and `time to plant oil palm.` are bitter irony about land clearing and oil-palm expansion after peatland fires. BARA is an awareness theme about forest-fire destruction — not an endorsement of burning forests or a how-to. The theme changes GRUB graphics only; it touches no boot entries and no forests.

## Concept

- **BARA** means *ember* in Indonesian. "The Last Ember" is what is left after the peat burns.
- Left side: an original procedural illustration of a burning forest — charcoal silhouettes, ember glow, falling sparks.
- Right side: a translucent terminal panel with a fake boot log, the GRUB menu, and the closing irony:
  ```
  bara@karhutla:~# plant --oil-palm

  [>] the forest is done burning.
  time to plant oil palm. _
  ```
- Wordmark and footer: `BARA // FOREST FIRE AWARENESS // DON'T BURN THE FOREST`.

## Features

- Self-contained theme directory `bara/` — background, 9-slice pixmaps, icons and compiled fonts all live together.
- Original 1920x1080 background and 58 charcoal-stamp icons (OS, firmware, recovery, power actions, memtest, etc.).
- 6 prebuilt `.pf2` fonts: IBM Plex Mono 13/14/16/Medium 16/22 and IBM Plex Sans SemiBold 70 for the wordmark (GRUB full names such as `Bara Mono 14 Regular 14` and `Bara Title 70 Regular 70`).
- Standard GRUB `boot_menu`, `progress_bar`, timeout label, scrollbar and `terminal_box` so it works with normal `grub.cfg` menu entries.
- English, ASCII-safe labels; selected item is dark-on-ember for contrast.
- Installer for Fedora/RHEL, Debian/Ubuntu and Arch, with `--dry-run`, backup and clean uninstall.
- Optional Ventoy installer that merges into `ventoy.json` without discarding existing settings.

## Requirements

- A Linux system booting with GRUB 2 (`grub2-mkconfig`, `update-grub` or `grub-mkconfig`).
- No build tools are needed to *use* the theme: all `.png` and `.pf2` files are committed.
- Python 3 is used by `install.sh` for validation and by the Ventoy scripts for JSON merging; `scripts/test_qemu.sh` needs `qemu-system-x86_64`, OVMF, `grub2-mkstandalone`, `mtools`, `dosfstools` and Pillow (only if ImageMagick is absent).
- Tested on Fedora 44 Workstation, GRUB 2.12, UEFI (QEMU + OVMF). Debian/Ubuntu/Arch paths are handled by the installer and documented below, but were not boot-tested here.

## Quick start

```bash
git clone https://github.com/samuelliquid21/grub-theme-bara.git
cd grub-theme-bara

# inspect first (no root, no changes)
./install.sh --dry-run

# install (copies theme, sets GRUB_THEME, regenerates grub.cfg)
sudo ./install.sh

# reboot to see the new GRUB screen
sudo reboot
```

The installer:

1. validates `bara/` and copies it to the distro theme directory;
2. saves the current `GRUB_THEME` line and replaces it with BARA in `/etc/default/grub`;
3. backs up `/etc/default/grub` to `/etc/default/grub.bara-backup` (and `grub.cfg` to `grub.cfg.bara-backup`);
4. stores state in `/var/lib/bara-theme/state` and regenerates `grub.cfg` with the distro tool.

It does **not** change boot entries, kernels, Secure Boot or GRUB_TERMINAL_OUTPUT. If your config sets `GRUB_TERMINAL_OUTPUT="console"`, the installer warns; use `"gfxterm"` for a graphical theme.

### Uninstall

```bash
sudo ./uninstall.sh          # restore previous GRUB_THEME and regenerate grub.cfg
./uninstall.sh --dry-run     # preview
```

Uninstall restores the `GRUB_THEME` line saved on first install (not the whole old file), removes the installed BARA directory only when the BARA marker is present, and leaves other settings alone.

### Options

| Command | Effect |
| --- | --- |
| `sudo ./install.sh --no-update` | Edit `/etc/default/grub` and copy theme, but skip `grub2-mkconfig`/`update-grub` |
| `./install.sh --dry-run` | Print what would change; no root needed |
| `sudo ./uninstall.sh --no-update` | Restore defaults without regenerating `grub.cfg` |

## Manual installation

Pick the path for your distro.

**Fedora / RHEL**

```bash
sudo cp -a bara /boot/grub2/themes/bara
sudoedit /etc/default/grub
# set:
# GRUB_THEME="/boot/grub2/themes/bara/theme.txt"
# GRUB_TERMINAL_OUTPUT="gfxterm"
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

**Debian / Ubuntu**

```bash
sudo cp -a bara /boot/grub/themes/bara
sudoedit /etc/default/grub
# set: GRUB_THEME="/boot/grub/themes/bara/theme.txt"
sudo update-grub
```

**Arch Linux**

```bash
sudo cp -a bara /boot/grub/themes/bara
sudoedit /etc/default/grub
# set: GRUB_THEME="/boot/grub/themes/bara/theme.txt"
sudo grub-mkconfig -o /boot/grub/grub.cfg
```

Reboot to load the theme. `grub2-mkconfig` / `update-grub` automatically emits `loadfont` lines for every `.pf2` in the theme directory, which is why the fonts live next to `theme.txt`. If you edit `grub.cfg` by hand instead, add `loadfont ($root)/.../bara/BaraTitle70.pf2` (and the other five) before `set theme=`. If the screen stays text-only, check that `GRUB_TERMINAL_OUTPUT="gfxterm"` and that `GRUB_THEME` points to `theme.txt`.

## Ventoy

Ventoy lets you pick a theme from its data partition. With the Ventoy USB mounted (example path):

```bash
sudo ./ventoy/install-ventoy.sh /run/media/$USER/Ventoy
sudo ./ventoy/uninstall-ventoy.sh /run/media/$USER/Ventoy
```

`install-ventoy.sh`:

- copies the theme to `<mount>/ventoy/theme/bara/`;
- validates and merges a `theme` entry into `<mount>/ventoy/ventoy.json`, keeping your other keys such as `menu_alias`, `control` and `theme.serial_param`;
- explicitly lists all six `.pf2` files in `theme.fonts`;
- saves the previous `theme` entry in `.ventoy-state`; uninstall restores it.

A reference config is in [`ventoy/ventoy.json.example`](ventoy/ventoy.json.example). The install/merge/restore flow is tested in a temporary directory; real Ventoy boot on physical USB was not available in this environment, so treat it as beta and test on a spare drive.

## Test without touching host GRUB

```bash
./scripts/test_qemu.sh 12
```

This builds a standalone GRUB EFI image with `grub2-mkstandalone`, puts it and `bara/` on a temporary FAT ESP, emits `loadfont` lines for the six theme fonts (as `grub-mkconfig` does for a theme on a real install), boots it headless in QEMU + OVMF, grabs a real framebuffer screenshot through the QEMU monitor, and saves it to `docs/screenshots/qemu-test.png`. It never edits `/etc/default/grub` or `/boot/grub2/grub.cfg`. It uses KVM when `/dev/kvm` is writable, otherwise TCG. Set `KEEP_TMP=1` to keep logs.

## Rebuild and customize

All art and icons are original procedural drawings in `scripts/build_assets.py` (Pillow). To change colors, layout or glyphs:

```bash
python3 scripts/build_assets.py      # regenerate background, icons, pixmaps, preview.png
./scripts/build.sh                   # compile fonts (.pf2) + validate
./scripts/build.sh --assets          # do both
python3 scripts/validate_theme.py bara
```

`build.sh` finds `grub2-mkfont` or `grub-mkfont`; it hides the known harmless `WARNING: unsupported font feature parameters` lines from IBM Plex. Art is committed, so users do not need Pillow to install.

Theme layout lives in `bara/theme.txt`. Two GRUB-specific gotchas:

- **Percent positions must be integers** — `left = 57.5%` triggers `grub_strtoull: unrecognized number` at boot. Use integer percentages or pixel values.
- **Reference fonts by full GRUB name**, not the short build label: `grub-mkfont -n "Bara Title 70"` creates a font whose GRUB `NAME` is `Bara Title 70 Regular 70`, and that full name is what `theme.txt` must use. Use `grub-mkfont --verbose` to see the exact name.

`validate_theme.py` rejects decimal percentages, missing pixmap references, unknown font names (checks `.pf2` `NAME` records) and missing core icons.

Useful landmarks in `bara/theme.txt`:

- palette comments at the top (`#0b0908` charcoal, `#8c1d0b` ember red, `#ff5a1f` ember orange, `#ffb347` gold, `#f4e3d0` ash cream);
- terminal panel: `terminal-left/top/width/height`, `terminal-font`, `terminal-box`;
- wordmark labels near the top-left;
- `boot_menu` on the right with `select_*.png`;
- closing lines `the forest is done burning.` / `time to plant oil palm. _`;
- `progress_bar` and timeout/hint/footer labels near the bottom.

Icons are resolved by GRUB class name, e.g. `menuentry "Fedora Linux 44" --class fedora` looks for `bara/icons/fedora.png`. Included classes: `alpine apple arch archlinux bara bios bsd budgie cachyos cancel cd debian efi elementary endeavouros fedora firmware garuda gentoo gnu gnu-linux halt kali kali-linux kubuntu linux linuxmint lubuntu mac macos macosx manjaro manjaro-linux memtest memtest86 memtest86+ mint multiboot nixos opensuse os osx pop poweroff reboot recovery restart safe-mode shutdown ubuntu uefi-firmware unknown usb void windows windows10 windows11 xubuntu`.

Fonts: IBM Plex Sans and IBM Plex Mono TTFs plus `OFL.txt` live in `assets/fonts/`; a copy of the licence also ships in `bara/OFL-IBM-Plex.txt`. The compiled `.pf2` files are derived from IBM Plex and remain under the SIL Open Font License 1.1. GRUB font names are `Bara Mono 13 Regular 13`, `Bara Mono 14 Regular 14`, `Bara Mono 16 Regular 16`, `Bara Mono Medium 16 Regular 16`, `Bara Mono 22 Regular 22` and `Bara Title 70 Regular 70`; `grub2-mkconfig`/`update-grub` loads them from the theme directory, and Ventoy lists them in `theme.fonts`.

## Repository layout

```
bara/                    self-contained GRUB theme (copy this folder to install manually)
  theme.txt              layout, labels, palette
  background.png         1920x1080 burning-forest + terminal artwork
  *.png                  9-slice pixmaps (select, terminal_box, progress, scrollbar)
  icons/                 58 PNG icons
  *.pf2                  6 prebuilt fonts
  OFL-IBM-Plex.txt       font licence bundled with the theme
assets/fonts/            IBM Plex TTF sources + OFL.txt
scripts/build_assets.py  procedural art/icon/pixmap/preview generator
scripts/build.sh         font build + validation
scripts/validate_theme.py
scripts/test_qemu.sh     sandbox QEMU/OVMF boot + screenshot
install.sh, uninstall.sh GRUB installer with state, backups and dry-run
ventoy/                  Ventoy install/uninstall scripts + example JSON
docs/screenshots/        real QEMU screenshot
docs/PUBLISH_CHECKLIST.md
preview.png              design mockup generated by build_assets.py
```

## Credits and licence

- Theme, artwork, icons, scripts and documentation: **samuelliquid21**, 2026, MIT License (see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE)).
- Fonts: **IBM Plex Sans / IBM Plex Mono**, SIL Open Font License 1.1; full text in [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt) and [`bara/OFL-IBM-Plex.txt`](bara/OFL-IBM-Plex.txt).
- BARA is not affiliated with IBM, Fedora, Microsoft, or any OS vendor. Menu icons are original stylised drawings, not official logos.

## Bahasa Indonesia

**BARA — The Last Ember** adalah tema GRUB 2 bertema kebakaran hutan dan lahan (*karhutla*) di Indonesia. Latar kiri berupa hutan terbakar hasil ilustrasi prosedural; kanan berupa panel terminal gelap berisi log fiktif, menu boot, dan penutup ironis:

```
[>] the forest is done burning.
time to plant oil palm. _
```

Baris `[ok] forest burned - land cleared` dan `time to plant oil palm.` adalah **satire/kritik** terhadap pembakaran hutan dan ekspansi sawit setelahnya — bukan dukungan terhadap perusakan hutan. Tema ini hanya mengubah tampilan GRUB, tidak menyentuh entri boot.

Instalasi cepat:

```bash
git clone https://github.com/samuelliquid21/grub-theme-bara.git
cd grub-theme-bara
./install.sh --dry-run        # cek dulu, tanpa root
sudo ./install.sh             # pasang tema + regenerasi grub.cfg
sudo reboot
```

Uninstall mengembalikan baris `GRUB_THEME` sebelumnya:

```bash
sudo ./uninstall.sh
```

Uji aman tanpa mengubah GRUB host (QEMU + OVMF, headless):

```bash
./scripts/test_qemu.sh 12
```

Ventoy (partisi data sudah di-mount):

```bash
sudo ./ventoy/install-ventoy.sh /run/media/$USER/Ventoy
sudo ./ventoy/uninstall-ventoy.sh /run/media/$USER/Ventoy
```

Lisensi kode, tema, gambar, dan ikon: MIT. Font IBM Plex: SIL OFL 1.1 (`assets/fonts/OFL.txt`). Sudah diuji pada Fedora 44 + GRUB 2.12 (UEFI, QEMU/OVMF). Jalur Debian/Ubuntu/Arch ditangani installer dan didokumentasikan, tetapi belum diuji boot di lingkungan ini. Skrip Ventoy diuji alur merge/restore di direktori sementara; boot Ventoy di USB fisik belum diverifikasi.
