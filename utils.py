from db import  is_file_already_proceesed
from pathlib import Path

def filter_processed_files(file_path_list:list):
    file_name_list = [Path(file_name).name for file_name in file_path_list]
    is_file_processed = is_file_already_proceesed(file_name_list)
    filtered_files = [file_path for file_path in file_path_list if not is_file_processed[Path(file_path).name]]
    return filtered_files
        