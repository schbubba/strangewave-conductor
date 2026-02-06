#!/usr/bin/env python3
"""
Generate requirements.txt by scanning Python files for imports.
"""

import os
import re
import ast
from pathlib import Path
from typing import Set, Dict

# Standard library modules (Python 3.8+) - don't include in requirements
STDLIB_MODULES = {
    'abc', 'aifc', 'argparse', 'array', 'ast', 'asynchat', 'asyncio', 'asyncore',
    'atexit', 'audioop', 'base64', 'bdb', 'binascii', 'binhex', 'bisect', 'builtins',
    'bz2', 'calendar', 'cgi', 'cgitb', 'chunk', 'cmath', 'cmd', 'code', 'codecs',
    'codeop', 'collections', 'colorsys', 'compileall', 'concurrent', 'configparser',
    'contextlib', 'contextvars', 'copy', 'copyreg', 'cProfile', 'crypt', 'csv',
    'ctypes', 'curses', 'dataclasses', 'datetime', 'dbm', 'decimal', 'difflib',
    'dis', 'distutils', 'doctest', 'email', 'encodings', 'enum', 'errno', 'faulthandler',
    'fcntl', 'filecmp', 'fileinput', 'fnmatch', 'fractions', 'ftplib', 'functools',
    'gc', 'getopt', 'getpass', 'gettext', 'glob', 'graphlib', 'grp', 'gzip', 'hashlib',
    'heapq', 'hmac', 'html', 'http', 'imaplib', 'imghdr', 'imp', 'importlib', 'inspect',
    'io', 'ipaddress', 'itertools', 'json', 'keyword', 'lib2to3', 'linecache', 'locale',
    'logging', 'lzma', 'mailbox', 'mailcap', 'marshal', 'math', 'mimetypes', 'mmap',
    'modulefinder', 'msilib', 'msvcrt', 'multiprocessing', 'netrc', 'nis', 'nntplib',
    'numbers', 'operator', 'optparse', 'os', 'ossaudiodev', 'parser', 'pathlib', 'pdb',
    'pickle', 'pickletools', 'pipes', 'pkgutil', 'platform', 'plistlib', 'poplib',
    'posix', 'posixpath', 'pprint', 'profile', 'pstats', 'pty', 'pwd', 'py_compile',
    'pyclbr', 'pydoc', 'queue', 'quopri', 'random', 're', 'readline', 'reprlib',
    'resource', 'rlcompleter', 'runpy', 'sched', 'secrets', 'select', 'selectors',
    'shelve', 'shlex', 'shutil', 'signal', 'site', 'smtpd', 'smtplib', 'sndhdr',
    'socket', 'socketserver', 'spwd', 'sqlite3', 'ssl', 'stat', 'statistics', 'string',
    'stringprep', 'struct', 'subprocess', 'sunau', 'symbol', 'symtable', 'sys', 'sysconfig',
    'syslog', 'tabnanny', 'tarfile', 'telnetlib', 'tempfile', 'termios', 'test', 'textwrap',
    'threading', 'time', 'timeit', 'tkinter', 'token', 'tokenize', 'trace', 'traceback',
    'tracemalloc', 'tty', 'turtle', 'turtledemo', 'types', 'typing', 'unicodedata',
    'unittest', 'urllib', 'uu', 'uuid', 'venv', 'warnings', 'wave', 'weakref', 'webbrowser',
    'winreg', 'winsound', 'wsgiref', 'xdrlib', 'xml', 'xmlrpc', 'zipapp', 'zipfile',
    'zipimport', 'zlib', 'zoneinfo'
}

# Common package name mappings (import name -> package name)
PACKAGE_MAPPINGS = {
    'cv2': 'opencv-python',
    'PIL': 'Pillow',
    'yaml': 'PyYAML',
    'sklearn': 'scikit-learn',
    'bs4': 'beautifulsoup4',
    'dotenv': 'python-dotenv',
    'dateutil': 'python-dateutil',
    'jose': 'python-jose',
    'multipart': 'python-multipart',
}


def get_imports_from_file(filepath: Path) -> Set[str]:
    """Extract all import statements from a Python file."""
    imports = set()
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the file into an AST
        tree = ast.parse(content, filename=str(filepath))
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    # Get the top-level package name
                    package = alias.name.split('.')[0]
                    imports.add(package)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    # Get the top-level package name
                    package = node.module.split('.')[0]
                    imports.add(package)
    
    except (SyntaxError, UnicodeDecodeError) as e:
        print(f"⚠️  Warning: Could not parse {filepath}: {e}")
    
    return imports


def scan_directory(root_dir: Path, exclude_dirs: Set[str] = None) -> Set[str]:
    """Scan directory for all Python files and collect imports."""
    if exclude_dirs is None:
        exclude_dirs = {
            '__pycache__', '.git', '.venv', 'venv', 'env', 'ENV',
            'node_modules', '.runtime', '.cache', '.models', 'build',
            'dist', 'eggs', '.eggs', '*.egg-info'
        }
    
    all_imports = set()
    python_files = []
    
    # Find all Python files
    for py_file in root_dir.rglob('*.py'):
        # Skip excluded directories
        if any(excluded in py_file.parts for excluded in exclude_dirs):
            continue
        python_files.append(py_file)
    
    print(f"📁 Found {len(python_files)} Python files to scan\n")
    
    # Extract imports from each file
    for py_file in python_files:
        imports = get_imports_from_file(py_file)
        if imports:
            all_imports.update(imports)
    
    return all_imports


def filter_third_party_packages(imports: Set[str]) -> Set[str]:
    """Filter out standard library and local modules."""
    third_party = set()
    
    for pkg in imports:
        # Skip standard library
        if pkg in STDLIB_MODULES:
            continue
        # Skip local/relative imports (single letter or starts with project name)
        if len(pkg) <= 2 and pkg.islower():
            continue
        
        third_party.add(pkg)
    
    return third_party


def map_package_names(imports: Set[str]) -> Set[str]:
    """Map import names to PyPI package names."""
    packages = set()
    
    for imp in imports:
        package_name = PACKAGE_MAPPINGS.get(imp, imp)
        packages.add(package_name)
    
    return packages


def get_installed_version(package_name: str) -> str:
    """Try to get installed version of a package."""
    try:
        import importlib.metadata
        version = importlib.metadata.version(package_name)
        return version
    except:
        return None


def main():
    # Get the directory to scan (current directory by default)
    root_dir = Path.cwd()
    
    print("=" * 60)
    print("🔍 StrangeWave Hub - Requirements Generator")
    print("=" * 60)
    print(f"📂 Scanning directory: {root_dir}\n")
    
    # Scan for imports
    all_imports = scan_directory(root_dir)
    
    # Filter to third-party packages
    third_party = filter_third_party_packages(all_imports)
    
    # Map to package names
    packages = map_package_names(third_party)
    
    print(f"✅ Found {len(packages)} third-party packages:\n")
    
    # Create requirements list with versions if available
    requirements = []
    for package in sorted(packages):
        version = get_installed_version(package)
        if version:
            req = f"{package}=={version}"
            print(f"   {package:30s} (v{version})")
        else:
            req = package
            print(f"   {package:30s} (version unknown)")
        requirements.append(req)
    
    # Write to requirements.txt
    output_file = root_dir / 'requirements.txt'
    with open(output_file, 'w') as f:
        f.write("# Generated by generate_requirements.py\n")
        f.write(f"# StrangeWave Hub - Python Dependencies\n\n")
        for req in requirements:
            f.write(f"{req}\n")
    
    print(f"\n✅ Requirements written to: {output_file}")
    print(f"\n💡 Tip: Review the file and adjust versions as needed")
    print(f"   Run: pip install -r requirements.txt")


if __name__ == '__main__':
    main()