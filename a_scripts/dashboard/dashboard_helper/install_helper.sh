#!/bin/zsh
set -e
SRC="${0:A:h}"  # 本脚本所在目录（a_scripts/dashboard/dashboard_helper）
APP="$HOME/Applications/DashboardHelper.app"
rm -rf "$APP"
osacompile -o "$APP" "$SRC/DashboardHelper.applescript"
mkdir -p "$APP/Contents/Resources"
cp "$SRC/helper.sh" "$APP/Contents/Resources/helper.sh"
PB=/usr/libexec/PlistBuddy
PL="$APP/Contents/Info.plist"
$PB -c "Add :CFBundleURLTypes array" "$PL"
$PB -c "Add :CFBundleURLTypes:0 dict" "$PL"
$PB -c "Add :CFBundleURLTypes:0:CFBundleURLName string huafan.dashboard-helper" "$PL"
$PB -c "Add :CFBundleURLTypes:0:CFBundleURLSchemes array" "$PL"
$PB -c "Add :CFBundleURLTypes:0:CFBundleURLSchemes:0 string dashboardhelper" "$PL"
xattr -dr com.apple.quarantine "$APP" 2>/dev/null || true
open "$APP"
echo "DashboardHelper 安装完成"
