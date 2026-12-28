# Forest Linux — Package Selection & Distro Defaults

Specification of the packages, repositories, and system-level app defaults shipped in the Forest Linux ISO (`iso/forest.kiwi`, `packages/forest-defaults/`, and `build-iso.sh`).

## Already Included (Baseline)

Pulled in via `iso/forest.kiwi` groups (`core`, `standard`, `hardware-support`, `base-graphical`, `fonts`, `multimedia`, `networkmanager-submodules`, `guest-desktop-agents`) and `forest` / `biome` dependencies:

- **Desktop shell & compositor:** `forest`, `forest-greeter`, `forest-logos`, `forest-release`, `biome`
- **File manager:** `pcmanfm-qt` (+ `gvfs`, `gvfs-fuse`, `gvfs-smb`, `gvfs-mtp`, `fuse-sshfs`)
- **Terminal:** `qterminal`
- **Fonts:** `jetbrains-mono-fonts`, `dejavu-sans-fonts` (+ Fedora `fonts` group)
- **Icons:** `papirus-icon-theme`, `hicolor-icon-theme`
- **Screenshot / locker / settings:** built into `forest` (`forest-screenshot`, `forest-locker`, `forest-settings`, `forest-logout`)
- **Firewall daemon:** `firewalld` (already pulled in by `standard` and enabled by Fedora's default preset)

---

## Default Applications

| Category | Package(s) | Notes |
|---|---|---|
| **Web browser** | `brave-browser` | Replaces `firefox`. Installed from Brave's official RPM repo so updates work via DNF. Set as default browser. |
| **Office suite** | `libreoffice` | Full metapackage (Writer, Calc, Impress, Draw, Math, Base). Unhide Start Center menu entry (see Config below). |
| **Text editor** | `featherpad` | Lightweight Qt 6 editor with tabs and syntax highlighting. |
| **Image viewer** | `lximage-qt` | Fast Qt 6 image viewer. |
| **Archive manager** | `lxqt-archiver` | Lightweight Qt 6 archiver; integrates with `pcmanfm-qt` right-click extract/compress. |
| **PDF / document viewer** | `evince` | GTK; preferred over `qpdfview` for polish/usability. |
| **Calculator** | `galculator` | Simple, lightweight GTK3 calculator. |
| **Media player** | `mpv` | Video/audio playback; no separate music player out of the box. |
| **Process manager** | `qps` | Lightweight Qt 6 process/task manager. |
| **Disk utility** | `gnome-disk-utility` | USB formatting, ISO mounting, partitioning, SMART health. |
| **Disk usage analyzer** | `baobab` | Visual disk space breakdown for finding large files/folders. |

---

## Desktop Plumbing & Hardware Support

Gaps not covered directly by Forest applets/settings:

- **Networking GUI:** `network-manager-applet` (`nm-applet` for systray Wi-Fi/VPN + `nm-connection-editor`)
- **Bluetooth GUI:** `blueman` (systray manager; lighter than KDE's `bluedevil`)
- **Audio mixer:** `pavucontrol-qt` (Qt 6; complements Forest's volume applet with per-app streams and device profiles)
- **Printing:** Fedora `printing` group + `system-config-printer` + `cups-pk-helper`
- **Firewall GUI:** `firewall-config` (frontend for `firewalld`, which is already included and enabled via `standard`)

---

## Repositories & Codecs

- **Brave Browser repo:**
  - Add `https://brave-browser-rpm-release.s3.brave.com/$basearch` (GPG key `brave-core.asc`) to `forest.kiwi` for ISO build, and ship `/etc/yum.repos.d/brave-browser.repo` on the installed system so `brave-browser` receives normal DNF updates.
- **RPM Fusion (Free & Nonfree):**
  - Install `rpmfusion-free-release` and `rpmfusion-nonfree-release` (matching Fedora base releasever `45`) so codecs and nonfree multimedia/firmware packages stay updated.
  - Swap/add full multimedia codecs:
    - `ffmpeg` (replaces `ffmpeg-free` via `<ignore name="ffmpeg-free"/>`; pulls `ffmpeg-libs`, which replaces `libav*-free` and provides `libavcodec-freeworld`)
    - `gstreamer1-plugins-ugly`, `gstreamer1-plugins-bad-freeworld`
    - Hardware video decode: `mesa-va-drivers-freeworld` (Mesa 26 on F45 obsoletes `mesa-vdpau-drivers-freeworld`), `intel-media-driver` (replaces `libva-intel-media-driver` via `<ignore name="libva-intel-media-driver"/>`)

---

## Distro-Level App Configuration (`forest-defaults` RPM)

Package system-level defaults in a new `noarch` RPM (`packages/forest-defaults/`, built alongside `forest-release` and `forest-logos`) so installed systems receive config updates via DNF and the defaults can also be installed manually on a standard Fedora system. Anything genuinely ISO-only (live session hooks, Calamares config) stays in `iso/root/`.

### 1. Brave as Default Browser
Ship `/etc/xdg/mimeapps.list` setting `brave-browser.desktop` as the default handler for:
- `text/html`
- `x-scheme-handler/http`
- `x-scheme-handler/https`
- `x-scheme-handler/about`
- `x-scheme-handler/unknown`

Also ship `/etc/yum.repos.d/brave-browser.repo` (enabled, GPG-checked) so Brave updates cleanly via DNF.

### 2. LibreOffice Start Center Menu Entry & Backend
- **Backend:** Keep Fedora's default `libreoffice-gtk3` (pulled in automatically via `Supplements: (libreoffice-core and gtk3)` — same as the dev host). Runs natively on Wayland and picks up Forest's synced GTK theme; avoids pulling KDE Frameworks (`libreoffice-kf6`, which also isn't auto-selected under `XDG_CURRENT_DESKTOP=Forest`).
- **Start Center entry:** Fedora's `/usr/share/applications/libreoffice-startcenter.desktop` sets `NoDisplay=true`, and editing `/usr/share/applications/` directly gets reverted on every `libreoffice-core` update.
  - Ship an override with `NoDisplay=false` (and `TryExec=libreoffice`) under a dedicated XDG data dir (`/usr/share/forest-defaults/applications/libreoffice-startcenter.desktop`), prepended to `XDG_DATA_DIRS` (before `/usr/share`) via `/etc/profile.d/forest-defaults.sh` and `/usr/lib/environment.d/50-forest-defaults.conf`. Keeping the exact `libreoffice-startcenter.desktop` ID preserves window-to-launcher matching in Forest's `AppIndex` and avoids shipping `/usr/local/` paths in an RPM.

### 3. QTerminal Defaults
Ship `/etc/xdg/qterminal.org/qterminal.ini` as a system-wide `QSettings` fallback (applies to `liveuser` and all new users while still allowing per-user overrides in `~/.config/qterminal.org/qterminal.ini`):

```ini
[General]
highlightCurrentTerminal=false
fontFamily=JetBrains Mono
fontSize=10
TerminalMargin=5
AudibleBell=false
ConfirmMultilinePaste=false
colorScheme=Linux
```

*(Window geometry, maximized state, and bookmarks path are intentionally omitted so QTerminal sizes cleanly on any monitor.)*

### 4. Taskbar Pins
- Left to the `forest` package's own `Taskbar.conf` (no distro override for now).

---

## Exclusions & Cleanups

- **Drop `firefox`** from `iso/forest.kiwi` (replaced by `brave-browser`).
- **Ignore `mcelog`** (`<ignore name="mcelog"/>`): legacy x86 Machine Check Exception daemon pulled in by `standard` that fails on VMs and unsupported CPUs.
- **Keep `<ignore name="lxqt-session"/>`** (prevents `pcmanfm-qt` weak deps from adding an LXQt login entry).

---

## Deferred / Intentionally Omitted

- **Software center / PackageKit GUI:** Skipped for now — planned custom Forest app center built on PackageKit (tracked in Forest's roadmap).
- **Flatpak / Flathub:** Skipped for now; revisit later if needed (note: PackageKit only handles native RPM/DNF packages; Flatpak would need separate `libflatpak` integration).
