%{!?forest_version:%global forest_version 0.16.0}
%{!?fedora_base:%global fedora_base 45}

Name:           forest-release
Version:        %{forest_version}
Release:        1.fc%{fedora_base}
Summary:        Forest Linux release files
License:        MIT
URL:            https://github.com/nicholasyoder/forest
BuildArch:      noarch

Requires:       fedora-repos(%{fedora_base})
Requires:       redhat-systemd-presets

# Independent OS version in os-release; keep Fedora's releasever for DNF/RPM repos.
Provides:       system-release = %{fedora_base}-1
Provides:       system-release(%{fedora_base})
Provides:       system-release(releasever) = %{fedora_base}
Provides:       redhat-release = %{fedora_base}-1

Conflicts:      fedora-release
Conflicts:      fedora-release-common
Conflicts:      fedora-release-identity
Conflicts:      generic-release
Conflicts:      generic-release-common

%description
Forest Linux release identity, DNF defaults, COPR chroot mapping, and RPM
distribution macros for Fedora %{fedora_base}-based Forest Linux images.

%install
install -d \
    %{buildroot}%{_prefix}/lib \
    %{buildroot}%{_sysconfdir} \
    %{buildroot}%{_sysconfdir}/dnf/plugins \
    %{buildroot}%{_rpmmacrodir} \
    %{buildroot}%{_datadir}/dnf5/libdnf.conf.d

cat > %{buildroot}%{_prefix}/lib/os-release <<'EOF'
NAME="Forest Linux"
VERSION="%{version}"
ID=forest
ID_LIKE=fedora
VERSION_ID=%{version}
PRETTY_NAME="Forest Linux %{version}"
ANSI_COLOR="0;38;2;42;148;51"
LOGO=forest-linux
CPE_NAME="cpe:/o:forest:forest_linux:%{version}"
DEFAULT_HOSTNAME="forest"
HOME_URL="https://github.com/nicholasyoder/forest"
BUG_REPORT_URL="https://github.com/nicholasyoder/forest/issues"
EOF
ln -s ../usr/lib/os-release %{buildroot}%{_sysconfdir}/os-release

echo "Forest Linux release %{version} (Fedora %{fedora_base} base)" > %{buildroot}%{_prefix}/lib/forest-release
ln -s ../usr/lib/forest-release %{buildroot}%{_sysconfdir}/forest-release
ln -s forest-release %{buildroot}%{_sysconfdir}/system-release
ln -s forest-release %{buildroot}%{_sysconfdir}/redhat-release

echo "cpe:/o:forest:forest_linux:%{version}" > %{buildroot}%{_prefix}/lib/system-release-cpe
ln -s ../usr/lib/system-release-cpe %{buildroot}%{_sysconfdir}/system-release-cpe

cat > %{buildroot}%{_prefix}/lib/issue <<'EOF'
\S
Kernel \r on \m (\l)

EOF
cat > %{buildroot}%{_prefix}/lib/issue.net <<'EOF'
\S
Kernel \r on \m (\l)
EOF
ln -s ../usr/lib/issue %{buildroot}%{_sysconfdir}/issue
ln -s ../usr/lib/issue.net %{buildroot}%{_sysconfdir}/issue.net

# Preserve %%fedora / %%fcN macros so third-party RPM instructions (e.g. RPM Fusion) work verbatim.
cat > %{buildroot}%{_rpmmacrodir}/macros.dist <<'EOF'
%%__bootstrap         ~bootstrap
%%fedora              %{fedora_base}
%%fc%{fedora_base}    1
%%distcore            .fc%%{fedora}
%%dist                %%{!?distprefix0:%%{?distprefix}}%%{expand:%%{lua:for i=0,9999 do print("%%{?distprefix" .. i .."}") end}}%%{distcore}%%{?with_bootstrap:%%{__bootstrap}}%%{?buildrelease:+build%%{buildrelease}}
%%dist_vendor         Forest
%%dist_name           Forest Linux
%%dist_purl_namespace forest
%%dist_home_url       https://github.com/nicholasyoder/forest
%%dist_bug_report_url https://github.com/nicholasyoder/forest/issues
EOF

cat > %{buildroot}%{_datadir}/dnf5/libdnf.conf.d/20-forest-defaults.conf <<'EOF'
[main]
best=False
pkg_gpgcheck=True
skip_if_unavailable=True
EOF

# Map COPR chroot detection to the underlying Fedora release instead of forest-<version>.
cat > %{buildroot}%{_sysconfdir}/dnf/plugins/copr.conf <<'EOF'
[main]
distribution = fedora
releasever = %{fedora_base}
EOF

%files
%{_prefix}/lib/os-release
%{_sysconfdir}/os-release
%{_prefix}/lib/forest-release
%{_sysconfdir}/forest-release
%{_sysconfdir}/system-release
%{_sysconfdir}/redhat-release
%{_prefix}/lib/system-release-cpe
%{_sysconfdir}/system-release-cpe
%{_prefix}/lib/issue
%{_prefix}/lib/issue.net
%config(noreplace) %{_sysconfdir}/issue
%config(noreplace) %{_sysconfdir}/issue.net
%{_rpmmacrodir}/macros.dist
%{_datadir}/dnf5/libdnf.conf.d/20-forest-defaults.conf
%config(noreplace) %{_sysconfdir}/dnf/plugins/copr.conf

%changelog
* Sat Dec 26 2026 Forest Project <https://github.com/nicholasyoder/forest> - 0.16.0-1
- Initial Forest Linux release package
