import yaml
import os

def load_conf(yaml_file_path:str) -> dict:
    """Loads a yaml config file

    Args:
        yaml_file_path (str): relative or absolute path to the yaml config file

    Returns:
        dict: The loaded configuration dictionary
    """
    with open(yaml_file_path, 'r') as f:
        conf = yaml.safe_load(f)
    return conf

