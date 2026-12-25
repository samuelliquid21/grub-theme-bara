# Publish checklist — `samuelliquid21/grub-theme-bara`

Run from the repository root on the build machine. Host GRUB must **not** be modified for testing.

## 1. Local quality gates

- [ ] `./scripts/build.sh` succeeds and ends with `:: done`.
  - Expected validator line: `ok: 7 pixmap refs, 6 fonts, 58 icons`.
  - Harmless `grub2-mkfont` warnings about unsupported font feature parameters are filtered by `build.sh`.
- [ ] `python3 scripts/validate_theme.py bara` exits 0 (includes decimal-percentage check).
- [ ] `bash -n install.sh uninstall.sh ventoy/install-ventoy.sh ventoy/uninstall-ventoy.sh scripts/build.sh scripts/test_qemu.sh`
- [ ] `./install.sh --dry-run` shows the expected destination (`/boot/grub2/themes/bara` on Fedora), current theme and restore line; makes no changes.
- [ ] `./scripts/test_qemu.sh 12` produces `docs/screenshots/qemu-test.png`; visually confirm:
  - [ ] seven menu entries visible and real IBM Plex fonts loaded (large gold `BARA` wordmark, not the tiny fallback font);
  - [ ] selected row + icons render;
  - [ ] progress bar and countdown no longer overlap;
  - [ ] closing lines `the forest is done burning.` / `time to plant oil palm. _` visible.
- [ ] Optional: test installer/uninstaller and Ventoy scripts in a temporary copy/fake mount as done during development.

## 2. Content review

- [ ] README claims match what was actually verified (QEMU/OVMF tested; host GRUB install not performed; Ventoy physical boot not verified).
- [ ] Satire note present in README and rendered in theme (`[ok] forest burned - land cleared` + `time to plant oil palm.`).
- [ ] MIT `LICENSE` present (pure MIT text so GitHub detects it); font notice in `NOTICE`; IBM Plex `OFL.txt` present in `assets/fonts/` and `bara/OFL-IBM-Plex.txt`.
- [ ] No personal paths, tokens, passwords, SSH keys or host backups in the working tree (`git status --ignored`; search for the builder's home directory path and exclude `.git`).
- [ ] Large files reasonable: repo under ~5 MB; `bara/background.png`, `preview.png`, QEMU screenshot around 0.8 MB each.

## 3. Git and GitHub

```bash
git init -b main
git add -A
git status
git commit -m "feat: BARA v1.0.0 — GRUB 2 forest-fire awareness theme"
gh auth status
# if the repository does not exist yet:
gh repo create samuelliquid21/grub-theme-bara --public --source=. --remote=origin --push
# or, if origin already exists / repo was created empty:
git remote add origin https://github.com/samuelliquid21/grub-theme-bara.git
git push -u origin main
```

- [ ] `gh repo view samuelliquid21/grub-theme-bara` shows the public repo.
- [ ] Create tag/release: `git tag -a v1.0.0 -m "BARA v1.0.0" && git push origin v1.0.0`.
- [ ] Add repository topics: `grub2`, `grub-theme`, `linux`, `fedora`, `indonesia`, `forest-fire`, `karhutla`, `ventoy`.
- [ ] Confirm README images load on GitHub (`docs/screenshots/qemu-test.png`, `preview.png`).
- [ ] Issue tracker: optional; note that this is an awareness theme and keep political/satire context explanatory, not partisan.

## 4. After publish (separate, explicit approval)

- [ ] Physical GRUB install on host: `sudo ./install.sh` (backup created), regenerate config, reboot, verify theme and normal boot. Roll back with `sudo ./uninstall.sh`.
- [ ] Test on a real Ventoy USB: `sudo ./ventoy/install-ventoy.sh <mount>`, boot, verify theme and fonts, then `uninstall-ventoy.sh`.
- [ ] Optional cross-distro boot checks in VMs: Debian/Ubuntu (`/boot/grub`) and Arch (`/boot/grub`).
