import yaml

def load_config(config_path="config/config.yaml"):
    """Loads configuration from the specified YAML file."""
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: Configuration file not found at {config_path}")
        return None
    except yaml.YAMLError as e:
        print(f"Error parsing configuration file: {e}")
        return None

if __name__ == '__main__':
    config = load_config()
    if config:
        print("Configuration loaded successfully:")
        print(config)