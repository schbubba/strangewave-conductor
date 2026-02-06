import os
from pyperclip import copy

def print_directory_tree(root_dir) -> None:
    """
    Prints the directory tree starting from the root_dir.
    """
    directory_string = ""
    for root, dirs, files in os.walk(root_dir):
        level = root.replace(root_dir, '').count(os.sep)
        indent = ' ' * 4 * level
        if (
            not root.startswith('./venv') 
            and not root.startswith('./.venv') 
            and not root.startswith('.\\venv') 
            and not root.startswith('.\\.venv')
            and not root.endswith('__pycache__')
            and not root.startswith('./.git')
            and not root.startswith('.\\.git')
            and not root.endswith('dist')
            and not root.endswith('logs')
            and not root.endswith('cypress')
            and not root.endswith('.vscode')
            and not root.endswith('.ionic')
            and not root.endswith('ssl')
            and not root.endswith('e2e')
            and not root.endswith('fixtures')
            and not root.endswith('support')
            and not root.endswith('assets')
            # and not 'cache' in root
            and not 'node_modules' in root
            ):
            directory_string += f'{indent}📂 {os.path.basename(root)}/\n'
            print(f'{indent}📂 {os.path.basename(root)}/')
            sub_indent = ' ' * 4 * (level + 1)
            for f in files:
                if (not f.endswith('.pyc') 
                    and not f.endswith('.pyo') 
                    and not f.endswith('.log')
                    and not f.startswith('.')
                    and not f.startswith('__init__')
                    ):
                    directory_string += f'{sub_indent}📄 {f}\n'
                    print(f'{sub_indent}📄 {f}')
    return directory_string

# Specify the starting directory (e.g., the current directory '.')
start_path = '.' 
directory_string = print_directory_tree(start_path)
copy(directory_string)