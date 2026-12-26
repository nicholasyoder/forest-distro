#!/bin/bash
# Build forest-release RPM. Usage: build.sh [forest-version] [out-dir]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
ver="${1:-0.16.0}"
out="${2:-$HOME/forest-branding-rpms}"

command -v rpmbuild >/dev/null || sudo dnf install -y -q rpm-build
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$out"
rpmbuild --quiet \
	-D "_topdir $tmp" \
	-D "forest_version $ver" \
	-bb "$here/forest-release.spec"
rm -f "$out"/forest-release-*.rpm
cp "$tmp"/RPMS/noarch/forest-release-*.rpm "$out/"
ls "$out"/forest-release-*.rpm
