#!/bin/bash
# Build forest-logos RPM from ../../branding/*.svg. Usage: build.sh [branding-dir] [out-dir]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
branding="${1:-$(cd "$here/../../branding" && pwd)}"
out="${2:-$HOME/forest-branding-rpms}"

extra_flags=()
if ! command -v rpmbuild >/dev/null; then
	sudo dnf install -y -q rpm-build librsvg2-tools
elif ! command -v rsvg-convert >/dev/null; then
	if command -v inkscape >/dev/null; then
		extra_flags+=(--nodeps)
	else
		sudo dnf install -y -q librsvg2-tools
	fi
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$out"
tar -C "$(dirname "$branding")" -czf "$tmp/SOURCES/forest-branding.tar.gz" "$(basename "$branding")"
rpmbuild --quiet \
	-D "_topdir $tmp" \
	"${extra_flags[@]}" \
	-bb "$here/forest-logos.spec"
rm -f "$out"/forest-logos-*.rpm
cp "$tmp"/RPMS/noarch/forest-logos-*.rpm "$out/"
ls "$out"/forest-logos-*.rpm
