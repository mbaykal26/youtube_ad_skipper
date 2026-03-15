#!/bin/bash
# Script to force HDMI output on Raspberry Pi
# Use this if your TV shows "No Signal"

echo "========================================="
echo "Force HDMI Output Configuration"
echo "========================================="
echo ""
echo "This will add HDMI force settings to your config."
echo "Your TV will receive signal even when powered off."
echo ""
read -p "Continue? [y/N]: " confirm

if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "Cancelled."
    exit 0
fi

CONFIG_FILE="/boot/firmware/config.txt"

# Backup config
echo "Creating backup..."
sudo cp "$CONFIG_FILE" "${CONFIG_FILE}.backup.$(date +%Y%m%d_%H%M%S)"

# Check if settings already exist
if grep -q "hdmi_force_hotplug" "$CONFIG_FILE"; then
    echo ""
    echo "⚠️  HDMI force settings already exist in config."
    echo "Please edit manually: sudo nano $CONFIG_FILE"
    exit 1
fi

# Add settings
echo ""
echo "Adding HDMI force settings..."
sudo tee -a "$CONFIG_FILE" > /dev/null << 'EOF'

# Force HDMI output (added by force_hdmi.sh)
hdmi_force_hotplug=1
hdmi_drive=2
hdmi_group=1
hdmi_mode=16
EOF

echo "✅ Settings added!"
echo ""
echo "Added to $CONFIG_FILE:"
echo "  hdmi_force_hotplug=1  (Force HDMI signal)"
echo "  hdmi_drive=2          (HDMI with audio)"
echo "  hdmi_group=1          (CEA mode - TVs)"
echo "  hdmi_mode=16          (1080p 60Hz)"
echo ""
echo "========================================="
echo "Reboot Required"
echo "========================================="
echo ""
echo "The changes will take effect after reboot."
read -p "Reboot now? [y/N]: " reboot_confirm

if [[ "$reboot_confirm" == "y" || "$reboot_confirm" == "Y" ]]; then
    echo "Rebooting in 3 seconds..."
    sleep 3
    sudo reboot
else
    echo ""
    echo "Please reboot manually when ready:"
    echo "  sudo reboot"
fi
