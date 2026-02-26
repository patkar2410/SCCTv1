import PyInstaller.__main__
import sys
import os

def build():
    # Determine separator for add-data based on OS
    sep = ';' if sys.platform.startswith('win') else ':'
    
    PyInstaller.__main__.run([
        'main.py',
        '--name=SalesCalculator',
        '--windowed',
        '--onedir',
        '--noconfirm',
        '--clean',
        # Add necessary data folders
        f'--add-data=config{sep}config',
        f'--add-data=database{sep}database',
        f'--add-data=repositories{sep}repositories',
        f'--add-data=services{sep}services',
        f'--add-data=ui{sep}ui',
        f'--add-data=utils{sep}utils',
    ])

if __name__ == "__main__":
    build()
