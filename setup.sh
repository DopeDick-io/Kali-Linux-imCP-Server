#!/bin/bash

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Define the path to the claude_desktop_config.json file
CONFIG_PATH="$HOME/.config/claude/claude_desktop_config.json"

# Create the config directory if it doesn't exist
mkdir -p "$(dirname "$CONFIG_PATH")"

# The new server configuration to be added
NEW_CONFIG='{
  "mcpServers": {
    "kali-security-testing": {
      "command": "python3",
      "args": [
        "'$SCRIPT_DIR'/src/kali_security_mcp.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}'

# Use the Python script to merge the configurations
python3 "$SCRIPT_DIR/merge_config.py" "$CONFIG_PATH" "$NEW_CONFIG"

echo "Configuration has been updated."
