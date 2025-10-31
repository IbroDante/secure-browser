#!/bin/bash
# Create temporary directory
temp_dir=$(mktemp -d)
cd "$temp_dir"

# Extract files
# (In a real implementation, you would embed the files in the script)
# For now, we'll assume they're in the same directory
cp "$(dirname "$0")/secure_browser.py" .
cp "$(dirname "$0")/config.json" .
cp "$(dirname "$0")/install.sh" .

# Run the installation script
chmod +x install.sh
./install.sh

# Clean up
cd /
rm -rf "$temp_dir"
