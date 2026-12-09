#!/bin/bash
set -e
# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.


REPO_URL="https://github.com/smartlegionlab/smart-token-manager.git"
APP_NAME="Smart Token Manager"
APP_ID="smart-token-manager"
INSTALL_DIR="$HOME/.local/share/$APP_ID"
VENV_DIR="$INSTALL_DIR/venv"
APPS_DIR="$HOME/.local/share/applications"
MENU_ENTRY="$APPS_DIR/$APP_ID.desktop"
DESKTOP_FILE="$APP_ID.desktop"
USER_DATA_DIR="$HOME/.config/smart_token_manager"
USER_DATA_FILE="$USER_DATA_DIR/tokens.json"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

info()  { echo -e "${GREEN}==>${NC} $*"; }
warn()  { echo -e "${YELLOW}==>${NC} $*"; }
error() { echo -e "${RED}==>${NC} $*" >&2; }
step()  { echo -e "${BOLD}${BLUE}[*]${NC} $*"; }

banner() {
    echo ""
    echo -e "${BOLD}${GREEN}==========================================${NC}"
    echo -e "${BOLD}${GREEN}  Smart Token Manager - Installer${NC}"
    echo -e "${BOLD}${GREEN}==========================================${NC}"
    echo ""
}

banner

echo "This installer will:"
echo "  1. Download the application source code"
echo "  2. Install it to:  $INSTALL_DIR"
echo "  3. Create a Python virtual environment and install dependencies"
echo "  4. Register the app in your application menu"
echo "  5. Optionally create a shortcut on your Desktop"
echo ""
echo -e "Your data will be stored separately in:"
echo -e "  ${BOLD}$USER_DATA_FILE${NC}"
echo "  (that folder is created by the app on first run)"
echo ""

step "Checking Python..."
if ! command -v python3 >/dev/null 2>&1; then
    error "python3 is required but not installed."
    exit 1
fi
PY_VER="$(python3 --version 2>&1)"
info "Found: $PY_VER"

step "Checking git..."
if ! command -v git >/dev/null 2>&1; then
    error "git is required but not installed."
    exit 1
fi
info "git found."

SOURCE_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -d "$SOURCE_DIR/smart_token_manager" ]; then
    info "Using local source: $SOURCE_DIR"
else
    step "Cloning repository..."
    SOURCE_DIR="$(mktemp -d)"
    info "From: $REPO_URL"
    info "Into: $SOURCE_DIR"
    git clone --depth 1 "$REPO_URL" "$SOURCE_DIR" >/dev/null 2>&1
    info "Repository cloned."
fi

step "Preparing install directory..."
if [ -d "$INSTALL_DIR" ]; then
    warn "Existing install found - removing it first."
    rm -rf "$INSTALL_DIR"
fi
mkdir -p "$INSTALL_DIR"
info "Install directory: $INSTALL_DIR"

step "Copying application files..."
cp -r "$SOURCE_DIR/app.py" "$INSTALL_DIR/"
cp -r "$SOURCE_DIR/smart_token_manager" "$INSTALL_DIR/"
cp -r "$SOURCE_DIR/data" "$INSTALL_DIR/" 2>/dev/null || true
cp "$SOURCE_DIR/requirements.txt" "$INSTALL_DIR/"
cp "$SOURCE_DIR/LICENSE" "$INSTALL_DIR/" 2>/dev/null || true
cp "$SOURCE_DIR/DISCLAIMER.md" "$INSTALL_DIR/" 2>/dev/null || true
info "Files copied."

step "Creating virtual environment..."
python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/pip" install --upgrade pip >/dev/null 2>&1
"$VENV_DIR/bin/pip" install -r "$INSTALL_DIR/requirements.txt" >/dev/null 2>&1
info "Dependencies installed."

step "Checking icon..."
ICON_PATH="$INSTALL_DIR/data/icons/icon.png"
if [ ! -f "$ICON_PATH" ]; then
    ICON_PATH="applications-development"
fi

step "Registering application menu entry..."
mkdir -p "$APPS_DIR"
cat > "$MENU_ENTRY" <<DESKTOP_ENTRY
[Desktop Entry]
Type=Application
Name=$APP_NAME
Comment=Deterministic token storage without token storage
Exec=$VENV_DIR/bin/python $INSTALL_DIR/app.py
Icon=$ICON_PATH
Terminal=false
Categories=Utility;Security;
DESKTOP_ENTRY
chmod +x "$MENU_ENTRY"
info "Menu entry created: $MENU_ENTRY"

DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ "${STTM_CREATE_DESKTOP_SHORTCUT:-0}" = "1" ] && [ -d "$DESKTOP_DIR" ]; then
    step "Creating Desktop shortcut..."
    cp "$MENU_ENTRY" "$DESKTOP_DIR/$DESKTOP_FILE"
    chmod +x "$DESKTOP_DIR/$DESKTOP_FILE"
    info "Desktop shortcut created: $DESKTOP_DIR/$DESKTOP_FILE"
else
    info "Desktop shortcut skipped. Set STTM_CREATE_DESKTOP_SHORTCUT=1 to enable."
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

echo ""
echo -e "${BOLD}${GREEN}==========================================${NC}"
echo -e "${BOLD}${GREEN}  Installation complete${NC}"
echo -e "${BOLD}${GREEN}==========================================${NC}"
echo ""
echo "  Application:      $INSTALL_DIR"
echo "  Virtual env:      $VENV_DIR"
echo "  Menu entry:       $MENU_ENTRY"
echo "  Your data folder: $USER_DATA_DIR"
echo ""
echo "  Launch: Application menu -> \"$APP_NAME\""
echo "  Or:     $VENV_DIR/bin/python $INSTALL_DIR/app.py"
echo ""
echo "  Uninstall:"
echo "  curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-token-manager/master/uninstall.sh | bash"
echo ""
