#!/bin/bash
# Build the live ISO in the forest-build VM from the newest local forest/biome RPMs.
# Output: out/*.iso
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(dirname "$here")"
virsh=(virsh -c qemu:///system)
vm=forest-build

mkdir -p "$here/out"
exec 9>"$here/out/.lock"
flock -n 9 || { echo "Another build is running" >&2; exit 1; }

[ "$("${virsh[@]}" domstate $vm | head -1)" = running ] || "${virsh[@]}" start $vm
ssh_opts=(-i ~/.ssh/forest_testvm -o IdentitiesOnly=yes -o StrictHostKeyChecking=no
	-o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=3)
for _ in $(seq 30); do
	ip=$("${virsh[@]}" domifaddr $vm | grep -oE '([0-9]+\.){3}[0-9]+' | head -1 || true)
	[ -n "$ip" ] && ssh "${ssh_opts[@]}" "$ip" true 2>/dev/null && break
	sleep 2
done
run() { ssh "${ssh_opts[@]}" "$ip" "$@"; }

newest() { ls "$root/$1/rpmbuild/RPMS/x86_64/$2"-[0-9]*.rpm | sort -V | tail -1; }
forest_rpm="$(newest forest forest)"
forest_ver="$(rpm -qp --qf '%{VERSION}' "$forest_rpm")"
rpms=("$forest_rpm" "$(newest forest forest-greeter)" "$(newest biome biome)")
printf 'Building Forest Linux %s with:\n' "$forest_ver"
printf '  %s\n' "${rpms[@]##*/}"

# Mounts left by an aborted build would make rm reach into the VM's own /dev, /proc.
run '! grep -q /srv/forest-iso /proc/mounts' || { echo "Stale mounts in $vm; reboot it" >&2; exit 1; }
run 'sudo rm -rf /srv/forest-iso && sudo mkdir -p /srv/forest-iso/repo'
rsync -a --chown=root:root --rsync-path='sudo rsync' -e "ssh ${ssh_opts[*]}" "$here/iso/" "$ip:/srv/forest-iso/desc/"
rsync -a --chown=root:root --rsync-path='sudo rsync' -e "ssh ${ssh_opts[*]}" "${rpms[@]}" "$ip:/srv/forest-iso/repo/"
# Our branding packages and patched Calamares (auto-rebuilds when packages/calamares/ changes).
rsync -a --delete -e "ssh ${ssh_opts[*]}" "$here/branding/" "$ip:branding/"
rsync -a --delete -e "ssh ${ssh_opts[*]}" "$here/packages/" "$ip:packages/"
run "packages/forest-release/build.sh '$forest_ver' && packages/forest-logos/build.sh ~/branding && packages/forest-defaults/build.sh"
run 'sudo cp ~/forest-branding-rpms/*.rpm /srv/forest-iso/repo/'
cal_hash="$(sha256sum "$here"/packages/calamares/* | sha256sum | cut -d' ' -f1)"
run "[ \"\$(cat calamares-rpms/.stamp 2>/dev/null)\" = '$cal_hash' ] || (packages/calamares/build.sh > calamares.log 2>&1 && printf '%s\n' '$cal_hash' > calamares-rpms/.stamp)" || { run 'tail -30 calamares.log'; exit 1; }
run 'sudo cp calamares-rpms/*.rpm /srv/forest-iso/repo/'
status=0
run 'sudo createrepo_c -q /srv/forest-iso/repo && sudo kiwi-ng --debug --kiwi-file=forest.kiwi system build \
	--description /srv/forest-iso/desc --target-dir /srv/forest-iso/out > /tmp/kiwi.log 2>&1' || status=$?
rsync -a -e "ssh ${ssh_opts[*]}" "$ip:/tmp/kiwi.log" "$here/out/"
[ $status = 0 ] || { grep -E 'ERROR|Error' "$here/out/kiwi.log" | tail -20; exit $status; }
rsync -a --sparse --chmod=F644 --rsync-path='sudo rsync' -e "ssh ${ssh_opts[*]}" "$ip:/srv/forest-iso/out/*.iso" "$here/out/"
ls -lh "$here"/out/*.iso
