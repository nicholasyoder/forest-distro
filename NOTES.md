# Distro Research

Scratch notes for building the Forest Linux distro using `forest/` as the desktop shell.

## Base distro

- **Fedora, final** (decided 2026-12-24, after running the dev machine on it; switched from Arch
  2026-11-10).
  - Why Fedora: middle ground between Debian stable's frozen versions and Arch's rolling
    release. ~6-month releases (~13-month support) with fairly current packages (e.g. wlroots
    0.20.2 shipped as an F44 update, which Trixie can't do), and updates go through
    Bodhi/openQA testing before reaching users. Fits a polished desktop for non-tinkerers better than Arch,
    where users absorb breakage and manual interventions.
  - Distro-building pieces: COPR (free hosted RPM builds per Fedora release) for the custom repo
    (Forest, Biome, default apps); KIWI for the ISO (see below).
    A remix may not use Fedora trademarks/branding (Fedora Remix guidelines).
  - Costs: `.deb` packaging in `pkgbuild/` must be ported to RPM specs; own packages need a
    rebuild/retest each Fedora release; no patent-encumbered codecs in Fedora proper (likely
    preconfigure RPM Fusion).
  - Previously chosen: **Arch** (rolling, pacman, `archiso` + Calamares, custom repo on top). Freshest
    packages and easiest to derive from, but more update risk on users.
  - Also considered: openSUSE Tumbleweed (rolling with openQA-gated snapshots; smaller
    distro-spinning community/toolchain).
  - Ruled out: Debian derivative (stable is too outdated for Biome/Forest, e.g. stuck on wlroots
    0.18 / Qt 6.8 on Trixie); atomic/image-based (bootc/OSTree/NixOS, which includes Fedora's
    atomic variants): appealing update safety but too big a paradigm shift from a traditional
    package manager; LFS/Yocto (no reuse / wrong shape for a general desktop distro).

## Decided

- **Name & repo (2026-12-26)**: **Forest Linux** (casually "Forest" where unambiguous); planned repo name `forest-distro`.
- **Versioning (2026-12-26)**: Independent version following the Forest desktop version (e.g. `0.16.0`) in `/etc/os-release` so it matches Forest's Settings → About page. `forest-release` keeps Fedora's base version (`45`) for `system-release(releasever)`, `%fedora` in `macros.dist`, and `/etc/dnf/plugins/copr.conf` so Fedora, RPM Fusion, and COPR repos keep working cleanly.
- **Branding (2026-12-26)**: Master vector assets in `branding/` (transparent softly-rounded octagon emblem with vibrant green F; integrated `Forest Linux` wordmark in `#2a9433` + Chakra Petch outlined paths; UI surfaces use Forest's `base-dark` QSS palette `#1e1e1e`/`#161616`/`#64aa64`). Don't pair the emblem horizontally next to the wordmark (repeated `F`); use either alone or stacked vertically. Packaged via `packages/forest-release/` and `packages/forest-logos/` (includes the custom `forest` Plymouth `two-step` boot theme: centered emblem, green spinner, bottom wordmark on `#0f0f0f`).
- **Default wallpaper (2026-12-26)**: Uses `forest`'s built-in abstract SVG default (`/usr/share/wallpapers/forest/forest.svg`, rendered in 16-bit with dithering in `forest` to avoid dark-gradient banding). No distro-specific photo wallpaper for now; if we add optional/distro wallpapers later, ship them in a separate `forest-backgrounds` package under `/usr/share/wallpapers/forest/` with a `CREDITS` file (e.g. Wikimedia Commons CC BY 2.0/CC0 photos) and optional default override.
- **Terminal**: package `qterminal`, configured to use `fonts-jetbrains-mono` as its default font.
- **Font**: package `fonts-jetbrains-mono`.
- **TTYs**: plain kernel consoles (`getty@`), not Fedora's default `kmscon`, which was buggy and slow
  to switch to on the dev machine (2026-12-23). Ship a systemd preset, sorted before Fedora's
  `90-default.preset`, with `disable kmsconvt@.service` and `enable getty@.service`. Uninstalling
  `kmscon` isn't a clean option while `initial-setup` is installed (it requires it).

## Installer (decided 2026-12-24)

- **Primary: Calamares.** User tried both in VMs (Fedora KDE 45 and Nobara 44) and preferred it; also
  Qt, so it fits Forest. **Backup: Anaconda WebUI**, only if Calamares can't be made to work.
- **Boot flow**: one live ISO with "Try" and "Install" boot entries; Install starts a bare Biome
  session running only the installer, triggered by a custom kernel argument.

### Calamares

- Branding: `/usr/share/calamares/branding/forest/` (`branding.desc`, Forest Dark `stylesheet.qss`,
  `show.qml`). Revisit Fedora's default ~300 MB EFI partition and Btrfs subvolumes `@root`, `@home`, `@boot`.
- F45 packages 3.3.14, which misreads filesystem names since KPMcore 26.12 (ext4 instead of Btrfs, no
  fstab entries for subvolumes, probably no swap). We rebuild it with a patch (`packages/calamares/`).
  Fixed upstream after 3.4.3 (d6d0b2b0f + 201bcb812, both needed); drop our patch once Fedora has both.
- Calamares' `sb-shim` bootloader mode is broken on F45 (still in upstream's development branch): bad `efibootmgr` arguments,
  and it runs `grub2-mkconfig` on the ESP. `forest-live/finalize-boot` sets up UEFI boot instead.
- Reference: Nobara (Fedora-based, themed Calamares): `Nobara-Project/calamares` and
  `Nobara-Project/nobara-images` (kickstarts) on GitHub. The public source may lag their ISO (its
  minimum disk is 10.5 GB, the 44 ISO wants 32).
- Untested: BIOS boot, encryption, manual partitioning, dual boot, Secure Boot, real hardware.

### Anaconda WebUI (backup)

- Packages `anaconda-live` + `anaconda-webui`; not `anaconda-gui` (GTK, slated for deprecation).
- Branding: Cockpit's `default` and `fedora` branding dirs symlink to
  `/usr/share/anaconda/pixmaps/webui.css` and `webui-header-logo.png`, which our own logos package
  can supply. Product name comes from `/etc/system-release`.
- Config: `/etc/anaconda/profile.d/<distro>.conf`, matched on os-release `ID`, `base_profile = fedora`,
  `hidden_webui_pages`, `webui_web_engine = slitherer` (list `slitherer` explicitly, else Firefox is
  pulled in). Keep `efi_dir = fedora`.
- No add-on support yet, so custom pages would mean patching it.

## ISO build (KIWI, decided 2026-12-24)

- Run `./build-iso.sh`: builds in the `forest-build` libvirt VM (Fedora 45 cloud image, SELinux
  permissive, passwordless sudo, SSH key `~/.ssh/forest_testvm`) from the newest local forest/biome
  RPMs. Output: `out/`. Takes ~5 min; KIWI caches packages in the VM.
- `iso/forest.kiwi` is the image definition, `iso/config.sh` runs in the image at build time, `iso/root/`
  is copied into it. Borrowed from Fedora's `releng/kiwi-descriptions` (`misc/fedora-kiwi-descriptions`,
  branch `f45`); Fedora retired its kickstarts in Dec 2025.
- The live session is set up by `/var/lib/livesys/livesys-session-extra` (live boots only), and the
  "Install" entry adds `forest.install` to the kernel command line (`forest-live/session`).
- First boot re-applies systemd presets, so services must be enabled in `50-forest.preset`, not just
  with `systemctl enable`.
- Uses `forest-release`, `forest-logos`, and `forest-defaults` instead of Fedora's release/logos packages. See `PACKAGES.md` for the full package set and distro defaults.

## Packaging gotchas

- **`pcmanfm-qt` drags in LXQt on Debian.** Its Recommends chain reaches `lxqt-session`
  (`pcmanfm-qt` → `lxqt-policykit` → `lxqt-session`), which adds an LXQt entry to the greeter
  (found 2026-10-05 on a clean Debian install). dnf also installs weak deps (`Recommends`) by
  default, so check Fedora's `pcmanfm-qt` dep chain too; exclude via KIWI's
  `<ignore>` or `patternType="onlyRequired"`. (Arch installs `optdepends` only on request.)

## Settled

- `sshd` stays enabled on installed systems (Fedora's preset); the user wants SSH on desktops too.

## Open questions (TODO)

- How to structure/host the custom package repo.
