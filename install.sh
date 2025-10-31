#!/bin/bash

# Determine the platform
OS=$(uname -s)

echo "Installing Universal Secure Browser..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script as root."
    exit 1
fi

# Common variables
INSTALL_DIR="/opt/UniversalSecureBrowser"
DESKTOP_FILE="/usr/share/applications/universalsecurebrowser.desktop"

# Create installation directory
mkdir -p "$INSTALL_DIR"

# Copy files
cp UniversalSecureBrowser "$INSTALL_DIR/"
cp config.json "$INSTALL_DIR/"

# Set permissions
chmod +x "$INSTALL_DIR/UniversalSecureBrowser"

if [ "$OS" = "Darwin" ]; then
    # macOS specific installation
    echo "Detected macOS"

    # Create app bundle structure
    APP_DIR="/Applications/UniversalSecureBrowser.app"
    CONTENTS_DIR="$APP_DIR/Contents"
    MACOS_DIR="$CONTENTS_DIR/MacOS"
    RESOURCES_DIR="$CONTENTS_DIR/Resources"

    mkdir -p "$MACOS_DIR"
    mkdir -p "$RESOURCES_DIR"

    # Copy executable to app bundle
    cp "$INSTALL_DIR/UniversalSecureBrowser" "$MACOS_DIR/"
    cp "$INSTALL_DIR/config.json" "$MACOS_DIR/"

    # Create Info.plist
    cat > "$CONTENTS_DIR/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>UniversalSecureBrowser</string>
    <key>CFBundleIdentifier</key>
    <string>com.example.UniversalSecureBrowser</string>
    <key>CFBundleName</key>
    <string>Universal Secure Browser</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>LSUIElement</key>
    <true/>
</dict>
</plist>
EOF

    # Set permissions for app bundle
    chmod +x "$MACOS_DIR/UniversalSecureBrowser"

    echo "Installation complete! The app is installed in /Applications."

elif [ "$OS" = "Linux" ]; then
    # Linux specific installation
    echo "Detected Linux"

    # Create desktop shortcut
    cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Universal Secure Browser
Comment=A secure web browser
Exec=$INSTALL_DIR/UniversalSecureBrowser
Icon=web-browser
Terminal=false
Categories=Network;WebBrowser;
EOF

    echo "Installation complete! You can find the application in your application menu."

else
    echo "Unsupported operating system: $OS"
    exit 1
fi