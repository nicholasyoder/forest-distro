# Distro Research

Scratch notes for eventually building a Linux distro using `forest/` as the desktop shell.
Local git repo, no remote yet.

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

- Branding: `/usr/share/calamares/branding/<name>/` (`branding.desc`, `stylesheet.qss`, QML
  slideshow); some pages have QML variants (`welcomeq`, `usersq`, ...). Pages/order in `settings.conf`.
- We own and must test the Fedora-specific config: bootloader, Btrfs layout, encryption, Secure Boot
  (Fedora's signed shim/grub expects `EFI/fedora`).
- F45 packages 3.3.14; upstream is at 3.4.3. Decide whether to use Fedora's or package our own.
- Reference: Nobara (Fedora-based, themed Calamares): `Nobara-Project/calamares` and
  `Nobara-Project/nobara-images` (kickstarts) on GitHub. The public source may lag their ISO (its
  minimum disk is 10.5 GB, the 44 ISO wants 32).
- Untested: running under Biome.

### Anaconda WebUI (backup)

- Packages `anaconda-live` + `anaconda-webui`; not `anaconda-gui` (GTK, slated for deprecation).
- Branding: Cockpit's `default` and `fedora` branding dirs symlink to
  `/usr/share/anaconda/pixmaps/webui.css` and `webui-header-logo.png`, which our own logos package
  can supply. Product name comes from `/etc/system-release`.
- Config: `/etc/anaconda/profile.d/<distro>.conf`, matched on os-release `ID`, `base_profile = fedora`,
  `hidden_webui_pages`, `webui_web_engine = slitherer` (list `slitherer` explicitly, else Firefox is
  pulled in). Keep `efi_dir = fedora`.
- No add-on support yet, so custom pages would mean patching it.

## ISO build tool (recommended 2026-12-24, awaiting confirmation)

- **KIWI** (`kiwi-cli`, `kiwi-systemdeps`; F45 has 11.1.31). Fedora retired `fedora-kickstarts`
  (Dec 2025); its images are now defined in `releng/kiwi-descriptions` on forge.fedoraproject.org
  (cloned at `misc/fedora-kiwi-descriptions`, use branch `f45`).
- Plan: a small standalone description of our own, borrowing from Fedora's (`components/liveinstall.xml`,
  `teams/lxqt.xml`, `config.sh`), not a fork of the whole repo. Drop the Anaconda packages, add
  `calamares`, Forest and Biome.
- "Try"/"Install" boot entries: edit our copy of `grub-x86.cfg.iso-template` (plain GRUB config, set
  by `grub_template=`); add the custom kernel argument to the Install entry.
- Calamares: Fedora's `unpackfs.conf` expects `sourcefs: ext4` at `/run/rootfsbase`, but Fedora's
  KIWI images are erofs. Nobara uses `sourcefs: file` (copy from the mounted path); try that first.
- Live user/autologin: `livesys-scripts` needs a Forest session, or do our own setup.
- Needs root. Local builds: `kiwi-build` wrapper in Fedora's repo; `--isolated` builds in a VM.
- Alternatives: `livemedia-creator` (lorax; still packaged, used by Nobara; runs Anaconda to build
  the image; Fedora no longer maintains kickstarts to base ours on). Image Builder (its Fedora live
  ISO is a fixed Workstation/Anaconda image type). `livecd-creator` (older still).

## Packaging gotchas

- **`pcmanfm-qt` drags in LXQt on Debian.** Its Recommends chain reaches `lxqt-session`
  (`pcmanfm-qt` → `lxqt-policykit` → `lxqt-session`), which adds an LXQt entry to the greeter
  (found 2026-10-05 on a clean Debian install). dnf also installs weak deps (`Recommends`) by
  default, so check Fedora's `pcmanfm-qt` dep chain too; exclude via KIWI's
  `<ignore>` or `patternType="onlyRequired"`. (Arch installs `optdepends` only on request.)

## Open questions (TODO)

- Package selection, distro name/logo, default app set, ISO release cadence
  (follow Fedora's ~6 months, or respin in between?), how to structure/host the custom package repo.
