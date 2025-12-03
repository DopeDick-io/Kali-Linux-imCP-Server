import json
import os
import sys

def merge_configs(base_config_path, new_config):
    if os.path.exists(base_config_path):
        with open(base_config_path, 'r') as f:
            base_config = json.load(f)
    else:
        base_config = {}

    if 'mcpServers' not in base_config:
        base_config['mcpServers'] = {}

    base_config['mcpServers'].update(new_config['mcpServers'])

    with open(base_config_path, 'w') as f:
        json.dump(base_config, f, indent=2)

if __name__ == '__main__':
    base_config_path = sys.argv[1]
    new_config_str = sys.argv[2]
    new_config = json.loads(new_config_str)
    merge_configs(base_config_path, new_config)
