#!/bin/bash
# Runs in the build VM: rebuild Fedora's calamares with our patches. Output: ~/calamares-rpms
set -euxo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
sudo dnf install -y -q rpm-build 'dnf5-command(builddep)' 'dnf5-command(download)'
rm -rf ~/calamares-build ~/calamares-rpms
mkdir -p ~/calamares-build ~/calamares-rpms && cd ~/calamares-build
dnf download -q --source calamares
rpm -D "_topdir $PWD" -i calamares-*.src.rpm
cp "$here"/*.patch SOURCES/
sed -i -e 's/^\(Release: *[0-9]*\)%{?dist}/\1.3.forest%{?dist}/' \
	-e '/^Patch1002:/a Patch2001: kpmcore-26.12-fs-names.patch\nPatch2002: forest-ui-polish.patch' SPECS/calamares.spec
grep -E '^(Release|Patch)' SPECS/calamares.spec
sudo dnf builddep -y -q SPECS/calamares.spec
rpmbuild -D "_topdir $PWD" -D 'debug_package %{nil}' -bb SPECS/calamares.spec
cp RPMS/x86_64/calamares-{3,libs-3}*.rpm ~/calamares-rpms/
ls ~/calamares-rpms
