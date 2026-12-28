%{!?fedora_base:%global fedora_base 45}

Name:           forest-defaults
Version:        0.1.0
Release:        1.fc%{fedora_base}
Summary:        Forest Linux system-level application defaults
License:        MIT
URL:            https://github.com/nicholasyoder/forest
BuildArch:      noarch

%description
System-level default application associations, QTerminal configuration, Brave
Browser repository definition, and desktop entry overrides for Forest Linux.

%install
install -d \
    %{buildroot}%{_sysconfdir}/xdg \
    %{buildroot}%{_sysconfdir}/xdg/qterminal.org \
    %{buildroot}%{_sysconfdir}/yum.repos.d \
    %{buildroot}%{_sysconfdir}/profile.d \
    %{buildroot}%{_prefix}/lib/environment.d \
    %{buildroot}%{_datadir}/forest-defaults/applications

cat > %{buildroot}%{_sysconfdir}/xdg/mimeapps.list <<'EOF'
[Default Applications]
text/html=brave-browser.desktop
x-scheme-handler/http=brave-browser.desktop
x-scheme-handler/https=brave-browser.desktop
x-scheme-handler/about=brave-browser.desktop
x-scheme-handler/unknown=brave-browser.desktop
EOF

cat > %{buildroot}%{_sysconfdir}/yum.repos.d/brave-browser.repo <<'EOF'
[brave-browser]
name=Brave Browser
enabled=1
gpgcheck=1
gpgkey=https://brave-browser-rpm-release.s3.brave.com/brave-core.asc
baseurl=https://brave-browser-rpm-release.s3.brave.com/$basearch
EOF

cat > %{buildroot}%{_sysconfdir}/xdg/qterminal.org/qterminal.ini <<'EOF'
[General]
highlightCurrentTerminal=false
fontFamily=JetBrains Mono
fontSize=10
TerminalMargin=5
AudibleBell=false
ConfirmMultilinePaste=false
colorScheme=Linux
EOF

# Unhide LibreOffice Start Center without touching the package-owned /usr/share copy.
cat > %{buildroot}%{_datadir}/forest-defaults/applications/libreoffice-startcenter.desktop <<'EOF'
[Desktop Entry]
Version=1.0
Terminal=false
NoDisplay=false
TryExec=libreoffice
Icon=libreoffice-startcenter
Type=Application
Categories=Office;X-Red-Hat-Base;X-SuSE-Core-Office;
Exec=libreoffice %U
MimeType=application/vnd.openofficeorg.extension;x-scheme-handler/vnd.libreoffice.cmis;x-scheme-handler/vnd.sun.star.webdav;x-scheme-handler/vnd.sun.star.webdavs;x-scheme-handler/vnd.libreoffice.command;x-scheme-handler/ms-word;x-scheme-handler/ms-powerpoint;x-scheme-handler/ms-excel;x-scheme-handler/ms-visio;x-scheme-handler/ms-access;
Name=LibreOffice
GenericName=Office
Comment=Launch applications to create text documents, spreadsheets, presentations, drawings, formulas, and databases, or open recently used documents.
StartupNotify=true
X-GIO-NoFuse=true
StartupWMClass=libreoffice-startcenter
X-KDE-Protocols=file,http,webdav,webdavs
Actions=Writer;Calc;Impress;Draw;Base;Math;

[Desktop Action Writer]
Name=Writer
Exec=libreoffice --writer

[Desktop Action Calc]
Name=Calc
Exec=libreoffice --calc

[Desktop Action Impress]
Name=Impress
Exec=libreoffice --impress

[Desktop Action Draw]
Name=Draw
Exec=libreoffice --draw

[Desktop Action Base]
Name=Base
Exec=libreoffice --base

[Desktop Action Math]
Name=Math
Exec=libreoffice --math
EOF

cat > %{buildroot}%{_sysconfdir}/profile.d/forest-defaults.sh <<'EOF'
# Prepend Forest distro defaults before /usr/share so desktop entry overrides win.
case ":${XDG_DATA_DIRS:-/usr/local/share:/usr/share}:" in
    *:/usr/share/forest-defaults:*) ;;
    *) export XDG_DATA_DIRS="/usr/share/forest-defaults:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}" ;;
esac
EOF

cat > %{buildroot}%{_prefix}/lib/environment.d/50-forest-defaults.conf <<'EOF'
XDG_DATA_DIRS=/usr/share/forest-defaults:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}
EOF

%files
%config(noreplace) %{_sysconfdir}/xdg/mimeapps.list
%config(noreplace) %{_sysconfdir}/yum.repos.d/brave-browser.repo
%dir %{_sysconfdir}/xdg/qterminal.org
%config(noreplace) %{_sysconfdir}/xdg/qterminal.org/qterminal.ini
%{_datadir}/forest-defaults/
%{_sysconfdir}/profile.d/forest-defaults.sh
%{_prefix}/lib/environment.d/50-forest-defaults.conf

%changelog
* Mon Dec 28 2026 Forest Project <https://github.com/nicholasyoder/forest> - 0.1.0-1
- Initial Forest Linux defaults package
