import os
import shutil

def list_directories_walk(start_dir='.'):
    """Lists all directories recursively using os.walk()."""
    directory_paths = []
    for root, dirs, files in os.walk(start_dir):
        for dir_name in dirs:
            # Construct and store the full path of the directory
            full_path = os.path.join(root, dir_name)
            directory_paths.append(full_path)
    return directory_paths

all_directories = list_directories_walk('.')
for directory in all_directories:
    if (
        not directory.startswith('./venv') 
        and not directory.startswith('./.venv')
        and not directory.startswith('.\\venv')
        and not directory.startswith('.\\.venv')
        ):
        print(directory)

        if directory.endswith('__pycache__'):
            print(f"Removing {directory}...")
            shutil.rmtree(directory)