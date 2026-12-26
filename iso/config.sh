#!/bin/bash
# Runs inside the image root at the end of KIWI's prepare step.
set -euxo pipefail

rm -f /var/lib/systemd/random-seed
echo uninitialized > /etc/machine-id

# Regenerated for each install by finalize-boot; saves ~270 MB.
rm -f /boot/*-0-rescue-* /boot/loader/entries/*.conf

passwd -d root
passwd -l root

# As Fedora's images do (https://github.com/OSInside/kiwi/issues/2198).
cat >> /etc/default/grub <<'EOF'
GRUB_DEFAULT=saved
GRUB_DISABLE_SUBMENU=true
GRUB_DISABLE_RECOVERY=true
EOF

# First boot (uninitialized machine-id) re-applies presets, so "systemctl enable" alone is lost.
# Plain kernel consoles instead of kmscon (see NOTES.md).
mkdir -p /usr/lib/systemd/system-preset
cat > /usr/lib/systemd/system-preset/50-forest.preset <<'EOF'
disable kmsconvt@.service
enable getty@.service
enable greetd.service
EOF
systemctl preset getty@.service kmsconvt@.service || :

systemctl enable greetd.service livesys.service livesys-late.service
systemctl set-default graphical.target

# Drop Calamares' upstream desktop entry so only "Install Forest" appears in menus.
rm -f /usr/share/applications/calamares.desktop

plymouth-set-default-theme forest
