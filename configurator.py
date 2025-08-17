#! /usr/bin/python3.12

import os
import re
import shutil
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory, render_template_string

# Initialize Flask application
app = Flask(__name__, static_folder='.', template_folder='.')

# --- Configuration Constants ---
# NOTE: These paths are relative to where you run app.py.
CONFIG_FILE_PATH = os.path.join('Libraries', 'define_dirs.py')
BACKUP_DIR_PATH = os.path.join('Libraries', 'backup')

# --- Helper Functions ---
def get_config_as_string():
    """Reads the content of the define_dirs.py file."""
    try:
        with open(CONFIG_FILE_PATH, 'r') as f:
            return f.read()
    except FileNotFoundError:
        # Create a basic file if it doesn't exist
        initial_content = (
            '# This is a sample configuration file.\n'
            'get_ctime_from_dir = False\n'
            'ignore_resized = True\n'
            'sd_full_dir = "/samba/public-q/Copias_Fotos_SD_Cards_y_cels"\n'
            'temp_struct_path = "/samba/public-q/Temp_Structs"\n'
            'repos_to_search_paths = ["/samba/public-q/Photos/Dir1", "/samba/badubko-q/Photos/Dir0"]\n'
            'files_to_ignore_path = "/samba/public-q/Photos/Test_New/20240919_files_to_ignore_clean.csv"\n'
            'predefined_repo_base_dir = "/samba"\n'
        )
        # Ensure the Libraries directory exists before writing
        os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
        with open(CONFIG_FILE_PATH, 'w') as f:
            f.write(initial_content)
        return initial_content
    except Exception as e:
        app.logger.error(f"Error reading config file: {e}")
        return None

def parse_config_string(config_str):
    """Parses a Python configuration string into a dictionary."""
    config = {}
    lines = config_str.splitlines()
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        if '=' in line:
            key, value_str = line.split('=', 1)
            key = key.strip()
            value_str = value_str.strip()

            # Handle different data types
            if value_str in ['True', 'False']:
                config[key] = (value_str == 'True')
            elif value_str.startswith('[') and value_str.endswith(']'):
                # Simple parsing for list of strings
                # Use re.findall to correctly extract strings including those with spaces
                items = re.findall(r"'(.*?)'|\"(.*?)\"", value_str)
                config[key] = [item[0] if item[0] else item[1] for item in items]
            elif value_str.startswith('"') or value_str.startswith("'"):
                config[key] = value_str.strip("'\"")
            else:
                config[key] = value_str # For numbers or other types
    return config

def write_config_file(new_config):
    """Writes the configuration dictionary back to the file."""
    # Ensure all expected keys are present to avoid KeyError
    default_repos = new_config.get('repos_to_search_paths', [])
    # Ensure paths are consistently formatted for writing
    formatted_repos = [f"'{repo}'" for repo in default_repos]

    output_lines = []
    output_lines.append(f"def define_dirs(): ")
    output_lines.append(f"    get_ctime_from_dir = {new_config.get('get_ctime_from_dir', False)}")
    output_lines.append(f"    ignore_resized = {new_config.get('ignore_resized', True)}")
    output_lines.append(f"    sd_full_dir = '{new_config.get('sd_full_dir', '')}'")
    output_lines.append(f"    temp_struct_path = '{new_config.get('temp_struct_path', '')}'")
    output_lines.append(f"    repos_to_search_paths = [{', '.join(formatted_repos)}]")
    output_lines.append(f"    files_to_ignore_path = '{new_config.get('files_to_ignore_path', '')}'")
    output_lines.append(f"    predefined_repo_base_dir = '{new_config.get('predefined_repo_base_dir', '')}'")
    output_lines.append(f"    return sd_full_dir, repos_to_search_paths, temp_struct_path, files_to_ignore_path, get_ctime_from_dir, ignore_resized")

    
    config_content = '\n'.join(output_lines)
    
    # Write to file
    with open(CONFIG_FILE_PATH, 'w') as f:
        f.write(config_content)

def backup_config_file():
    """Creates a timestamped backup of the configuration file."""
    if not os.path.exists(BACKUP_DIR_PATH):
        os.makedirs(BACKUP_DIR_PATH)
    
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    backup_filename = f"define_dirs_{timestamp}_back.py"
    backup_path = os.path.join(BACKUP_DIR_PATH, backup_filename)
    
    # Ensure config file exists before trying to copy
    if os.path.exists(CONFIG_FILE_PATH):
        shutil.copy(CONFIG_FILE_PATH, backup_path)
        return backup_path
    else:
        # If config file doesn't exist, nothing to back up, but we'll try to create it on read.
        return None

# --- Flask Routes ---
@app.route('/')
def serve_index():
    """Serves the main HTML page."""
    return send_from_directory('.', 'config_dirs.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serves static files (CSS, JS) from the current directory."""
    return send_from_directory('.', filename)

@app.route('/api/get_config', methods=['GET'])
def get_config():
    """API endpoint to read and parse the config file."""
    config_str = get_config_as_string()
    if config_str is None:
        return jsonify({"message": "Could not read or create config file."}), 500
    
    config = parse_config_string(config_str)
    return jsonify(config), 200

@app.route('/api/save_config', methods=['POST'])
def save_config():
    """API endpoint to save the configuration and create a backup."""
    new_config = request.get_json()
    if not new_config:
        return jsonify({"message": "Invalid JSON payload"}), 400
        
    try:
        backup_path = backup_config_file() # This handles if original doesn't exist
        write_config_file(new_config)
        
        backup_message = f". Backup created at {backup_path}" if backup_path else ""
        return jsonify({"message": f"Configuration saved successfully{backup_message}"}), 200
    except Exception as e:
        app.logger.error(f"Error saving config file: {e}")
        return jsonify({"message": f"Failed to save configuration: {e}"}), 500

@app.route('/api/list_dirs', methods=['GET'])
def list_dirs():
    """API endpoint to list subdirectories of a given path."""
    target_path = request.args.get('path', '/')

    # Basic path sanitization - ensure it's absolute
    # If the path is relative, make it absolute from the current working directory of app.py
    if not os.path.isabs(target_path):
        target_path = os.path.abspath(target_path)
    
    try:
        # Check if the path exists and is a directory
        if not os.path.isdir(target_path):
            return jsonify({"message": f"Path '{target_path}' does not exist or is not a directory."}), 404
        
        # List all directories in the target path
        directories = [d for d in os.listdir(target_path) if os.path.isdir(os.path.join(target_path, d))]
        
        return jsonify({
            "currentPath": target_path,
            "directories": sorted(directories)
        }), 200
    except Exception as e:
        app.logger.error(f"Error listing directories at {target_path}: {e}")
        return jsonify({"message": f"Failed to list directories: {e}"}), 500

@app.route('/api/create_dir', methods=['POST'])
def create_dir():
    """API endpoint to create a new directory."""
    data = request.get_json()
    new_dir_path = data.get('path')
    
    if not new_dir_path:
        return jsonify({"message": "Path is required"}), 400
        
    # Sanitize path to ensure it's absolute or relative to a controlled base
    if not os.path.isabs(new_dir_path):
        new_dir_path = os.path.abspath(new_dir_path) # Convert to absolute path

    try:
        os.makedirs(new_dir_path, exist_ok=True)
        return jsonify({"message": f"Directory '{new_dir_path}' created successfully"}), 200
    except Exception as e:
        app.logger.error(f"Error creating directory {new_dir_path}: {e}")
        return jsonify({"message": f"Failed to create directory: {e}"}), 500

if __name__ == '__main__':
    # Ensure the Libraries directory exists
    os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
    
    # Run the application
    app.run(debug=True)
