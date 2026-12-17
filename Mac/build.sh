#!/bin/bash
set -eu
cd "$(dirname "$0")"
app="Sounddeck.app/Contents"
mkdir -p "$app/MacOS"
swiftc -swift-version 5 -O Sounddeck.swift -o "$app/MacOS/Sounddeck"
cat > "$app/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Sounddeck</string>
<key>CFBundleName</key><string>Sounddeck</string>
<key>CFBundleIdentifier</key><string>local.thimorrow.Sounddeck</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1</string>
<key>LSUIElement</key><true/>
</dict></plist>
PLIST
codesign --force --sign - Sounddeck.app
codesign --verify --strict Sounddeck.app
"$app/MacOS/Sounddeck" --self-test
