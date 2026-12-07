import os, yaml
from context.reader.CSVReader import CSVReader
from context.reader.XlrdReader import XlrdReader
from context.reader.OpenPyXlReader import OpenPyXlReader
from context.reader.GenericTranslator import GenericTranslator


def get_raw_reader_for(filename, **kwargs):
    filepath = os.path.join(os.environ["RAW_FOLDER"], filename)
    if filepath.endswith(".csv"):
        return CSVReader(filepath, **kwargs)
    if filepath.endswith(".xls"):
        return XlrdReader(filepath, **kwargs)
    if filepath.endswith(".xlsx"):
        return OpenPyXlReader(filepath, **kwargs)
    raise ValueError(f"cannot open a reader for {filepath}")


def get_reader_for(filename, edition, **kwargs):
    return GenericTranslator(
        get_raw_reader_for(filename, **kwargs),
        edition,
        **kwargs
    )


def has_config_for(edition):
    filename = os.path.join(os.environ["CONFIG_FOLDER"], f"{edition}.yml")
    return os.path.exists(filename)


def get_config(edition):
    filename = os.path.join(os.environ["CONFIG_FOLDER"], f"{edition}.yml")
    with open(filename, 'r') as f:
        data = yaml.load(f, Loader=yaml.SafeLoader)
    config = data
    
    # Ensure 'fileconfig' key is always present
    if 'fileconfig' not in config:
        config['fileconfig'] = {}
    
    return config

def create_config(edition, config=None):
    default_config = {
        'filename': '', 
        'fileconfig': {},
        'min_certain_ratio': 0.9,
        'min_relevant_ratio': 0.63,
        'manual_matches': []
    }
    
    if config is None:
        config = default_config
    else:
        # Merge provided config with defaults, filling in missing attributes
        for key, value in default_config.items():
            if key not in config:
                config[key] = value
    
    filename = os.path.join(os.environ["CONFIG_FOLDER"], f"{edition}.yml")
    with open(filename, 'w') as f:
        yaml.dump(config, f)


def list_files_in_raw_folder():
    raw_folder = os.environ["RAW_FOLDER"]
    return [f for f in os.listdir(raw_folder) if not f.startswith('.')]

def list_files_in_configs_folder():
    config_folder = os.environ["CONFIG_FOLDER"]
    return [f for f in os.listdir(config_folder) if f.endswith('.yml')]

def list_unassigned_raw_files():
    raw_files = set(list_files_in_raw_folder())
    assigned_files = set()
    for config_file in list_files_in_configs_folder():
        edition = int(config_file.replace('.yml', ''))
        config = get_config(edition)
        assigned_files.add(config['filename'])
    unassigned_files = raw_files - assigned_files
    # Remove the INITIAL_DATA_FILE from the list
    initial_data_file = os.path.basename(os.environ["INITIAL_DATA_FILE"])
    if initial_data_file in unassigned_files:
        unassigned_files.remove(initial_data_file)
    return list(unassigned_files)