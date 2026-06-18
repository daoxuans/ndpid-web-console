#!/bin/bash
# Install ISG-Probe Web Console as a systemd service
set -euo pipefail

SERVICE_NAME="ndpid-web-console"
UNIT_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
SOURCE_UNIT="$(dirname "$0")/deploy/ndpid-web-console.service"

if [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: This script must be run as root (sudo)."
    exit 1
fi

echo "=== Installing ISG-Probe Web Console service ==="

# 1. Install the unit file
if [ ! -f "$SOURCE_UNIT" ]; then
    SOURCE_UNIT="/opt/ndpid-web-console/deploy/ndpid-web-console.service"
fi
if [ ! -f "$SOURCE_UNIT" ]; then
    echo "ERROR: Cannot find ndpid-web-console.service file."
    exit 1
fi

cp "$SOURCE_UNIT" "$UNIT_FILE"
echo "[OK] Installed $UNIT_FILE"

# 2. Ensure data directory exists
mkdir -p /opt/ndpid-web-console/data
echo "[OK] Data directory: /opt/ndpid-web-console/data"

# 3. Ensure the collector socket exists
if [ ! -S /tmp/ndpid-distributor.sock ]; then
    echo "[WARN] Collector socket /tmp/ndpid-distributor.sock not found."
    echo "       The service will start but won't receive events until the socket exists."
fi

# 4. Reload systemd and enable
systemctl daemon-reload
systemctl enable "$SERVICE_NAME"
echo "[OK] Enabled $SERVICE_NAME to start on boot"

# 5. Start the service
systemctl start "$SERVICE_NAME" || {
    echo "[FAIL] Could not start $SERVICE_NAME. Check logs:"
    echo "       journalctl -xeu $SERVICE_NAME"
    exit 1
}
echo "[OK] Started $SERVICE_NAME"

# 6. Show status
echo ""
echo "=== Service Status ==="
systemctl status "$SERVICE_NAME" --no-pager 2>&1 | head -20

echo ""
echo "=== Management Commands ==="
echo "  systemctl status $SERVICE_NAME     # Check status"
echo "  systemctl stop   $SERVICE_NAME     # Stop"
echo "  systemctl start  $SERVICE_NAME     # Start"
echo "  systemctl restart $SERVICE_NAME    # Restart"
echo "  journalctl -xeu  $SERVICE_NAME -f  # Follow logs"
echo "  systemctl disable $SERVICE_NAME    # Disable auto-start"
echo ""
echo "Installation complete. API at http://localhost:8000/api/v1/health"
