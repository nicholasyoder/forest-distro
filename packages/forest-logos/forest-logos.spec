%{!?fedora_base:%global fedora_base 45}

Name:           forest-logos
Version:        0.1.0
Release:        1.fc%{fedora_base}
Summary:        Forest Linux icons, logos, and boot splash artwork
License:        CC-BY-SA-4.0
URL:            https://github.com/nicholasyoder/forest
BuildArch:      noarch

Source0:        forest-branding.tar.gz
BuildRequires:  librsvg2-tools
BuildRequires:  python3
Requires:       plymouth-theme-spinner

Provides:       system-logos = %{version}-%{release}
Provides:       redhat-logos = %{version}-%{release}
Provides:       gnome-logos = %{version}-%{release}
Provides:       system-logos-httpd = %{version}-%{release}

Conflicts:      fedora-logos
Conflicts:      generic-logos

%description
Forest Linux emblems, wordmarks, hicolor icon theme entries, and the Forest
Plymouth boot splash theme replacing Fedora trademarks.

%prep
%autosetup -n branding

%build
render_svg() {
    local src="$1" dst="$2" width="$3"
    if command -v rsvg-convert >/dev/null; then
        rsvg-convert -w "$width" "$src" -o "$dst"
    else
        inkscape "$src" --export-width="$width" --export-filename="$dst" >/dev/null 2>&1
    fi
}

mkdir -p rendered/icons rendered/pixmaps rendered/plymouth/forest
for sz in 16 22 24 32 48 96 256; do
    render_svg forest-linux-emblem.svg "rendered/icons/forest-linux-${sz}.png" "$sz"
done
render_svg forest-linux-emblem.svg rendered/pixmaps/system-logo-white.png 256
render_svg forest-linux-wordmark-dark.svg rendered/plymouth/watermark.png 220

# Plymouth two-step header-image.png: 128x128 emblem with 36px bottom padding above the spinner.
python3 - <<'PY'
import re
with open("forest-linux-emblem.svg") as f:
    svg = f.read()
padded = re.sub(r'width="256"\s+height="256"\s+viewBox="0 0 64 64"',
                'width="128" height="164" viewBox="0 0 64 82"', svg, count=1)
with open("rendered/plymouth/header.svg", "w") as f:
    f.write(padded)
for i in range(1, 31):
    angle = (i - 1) * 12
    # 36x36 ring (r=14, C=87.96): ~105-deg green arc rotating 12 deg/frame.
    frame = f'''<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">
  <circle cx="18" cy="18" r="14" fill="none" stroke="#262626" stroke-width="2.5"/>
  <circle cx="18" cy="18" r="14" fill="none" stroke="#3dae46" stroke-width="2.5"
          stroke-linecap="round" stroke-dasharray="25.5 62.5" transform="rotate({angle} 18 18)"/>
</svg>'''
    with open(f"rendered/plymouth/throbber-{i:04d}.svg", "w") as f:
        f.write(frame)
PY
render_svg rendered/plymouth/header.svg rendered/plymouth/forest/header-image.png 128
for i in $(seq -w 1 30); do
    render_svg "rendered/plymouth/throbber-00${i}.svg" "rendered/plymouth/forest/throbber-00${i}.png" 36
done

%install
install -d \
    %{buildroot}%{_datadir}/forest-logos \
    %{buildroot}%{_datadir}/pixmaps \
    %{buildroot}%{_datadir}/plymouth/themes/spinner \
    %{buildroot}%{_datadir}/plymouth/themes/forest \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/places \
    %{buildroot}%{_sysconfdir}

install -m 0644 *.svg %{buildroot}%{_datadir}/forest-logos/
install -m 0644 forest-linux-emblem.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/forest-linux.svg
install -m 0644 forest-linux-emblem.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/start-here.svg
install -m 0644 forest-linux-emblem.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/places/start-here.svg

for sz in 16 22 24 32 48 96 256; do
    install -d %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/apps \
               %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/places
    install -m 0644 "rendered/icons/forest-linux-${sz}.png" \
        %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/apps/forest-linux.png
    ln -s forest-linux.png %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/apps/start-here.png
    ln -s ../apps/forest-linux.png %{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/places/start-here.png
done

install -m 0644 rendered/pixmaps/system-logo-white.png %{buildroot}%{_datadir}/pixmaps/system-logo-white.png
install -m 0644 rendered/plymouth/watermark.png %{buildroot}%{_datadir}/plymouth/themes/spinner/watermark.png
install -m 0644 rendered/plymouth/watermark.png %{buildroot}%{_datadir}/plymouth/themes/forest/watermark.png
install -m 0644 rendered/plymouth/forest/header-image.png %{buildroot}%{_datadir}/plymouth/themes/forest/header-image.png
install -m 0644 rendered/plymouth/forest/throbber-*.png %{buildroot}%{_datadir}/plymouth/themes/forest/

# Reuse spinner's password/keymap dialog sprites (plymouth-populate-initrd copies with -L).
for f in bullet.png capslock.png entry.png keyboard.png keymap-render.png lock.png; do
    ln -s "../spinner/$f" "%{buildroot}%{_datadir}/plymouth/themes/forest/$f"
done

cat > %{buildroot}%{_datadir}/plymouth/themes/forest/forest.plymouth <<'EOF'
[Plymouth Theme]
Name=Forest
Description=Forest Linux boot splash with centered emblem and bottom wordmark
ModuleName=two-step

[two-step]
Font=Cantarell 12
TitleFont=Cantarell Light 30
ImageDir=/usr/share/plymouth/themes/forest
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.5
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.382
HorizontalAlignment=.5
VerticalAlignment=.58
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.94
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x0f0f0f
BackgroundEndColor=0x0f0f0f
ProgressBarBackgroundColor=0x282828
ProgressBarForegroundColor=0x3dae46
MessageBelowAnimation=true

[boot-up]
UseEndAnimation=false

[shutdown]
UseEndAnimation=false

[reboot]
UseEndAnimation=false

[updates]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer

[system-reset]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Resetting System...
SubTitle=Do not turn off your computer
EOF

ln -s ../usr/share/icons/hicolor/16x16/apps/forest-linux.png %{buildroot}%{_sysconfdir}/favicon.png

%files
%{_datadir}/forest-logos/
%{_datadir}/icons/hicolor/*/apps/forest-linux.*
%{_datadir}/icons/hicolor/*/apps/start-here.*
%{_datadir}/icons/hicolor/*/places/start-here.*
%{_datadir}/pixmaps/system-logo-white.png
%{_datadir}/plymouth/themes/spinner/watermark.png
%{_datadir}/plymouth/themes/forest/
%{_sysconfdir}/favicon.png

%changelog
* Sat Dec 26 2026 Forest Project <https://github.com/nicholasyoder/forest> - 0.1.0-1
- Initial Forest Linux logos package
