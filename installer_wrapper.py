import sys
import os
import subprocess
import tempfile
import shutil

def main():
    # Extract files to a temporary directory
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Copy the embedded files to the temporary directory
        # In a real implementation, you would embed the files in the executable
        # For now, we'll assume they're in the same directory
        shutil.copy("install.bat", temp_dir)
        shutil.copy("secure_browser.py", temp_dir)
        shutil.copy("config.json", temp_dir)
        
        # Run the installation script
        os.chdir(temp_dir)
        subprocess.run(["install.bat"], shell=True)
    finally:
        # Clean up
        shutil.rmtree(temp_dir)

if __name__ == "__main__":
    main()