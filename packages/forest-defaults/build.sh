#!/bin/bash
# Build forest-defaults RPM. Usage: build.sh [out-dir]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:-$HOME/forest-branding-rpms}"

command -v rpmbuild >/dev/null || sudo dnf install -y -q rpm-build
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$out"
rpmbuild --quiet \
	-D "_topdir $tmp" \
	-bb "$here/forest-defaults.spec"
rm -f "$out"/forest-defaults-*.rpm
cp "$tmp"/RPMS/noarch/forest-defaults-*.rpm "$out/"
ls "$out"/forest-defaults-*.rpm
