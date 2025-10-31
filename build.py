import os
import sys
import subprocess
import platform
import shutil

def create_installer():
    """Create a platform-specific installer"""
    print("Creating installer...")
    
    # Create a temporary directory
    temp_dir = "temp_installer"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Copy files to the temporary directory
    shutil.copy("installer.py", temp_dir)
    shutil.copy("secure_browser.py", temp_dir)
    shutil.copy("config.json", temp_dir)
    
    # Create a self-extracting executable
    if platform.system() == "Windows":
        # Create a Windows executable
        cmd = [
            "pyinstaller",
            "--onefile",
            "--name=SecureBrowserInstaller",
            "--add-data=installer.py;.",
            "--add-data=secure_browser.py;.",
            "--add-data=config.json;.",
            "installer.py"
        ]
        subprocess.run(cmd, check=True)
        
        # Move the installer to the dist directory
        os.makedirs("dist", exist_ok=True)
        shutil.move("dist/SecureBrowserInstaller.exe", "dist")
        
    elif platform.system() == "Darwin":
        # Create a macOS executable
        cmd = [
            "pyinstaller",
            "--onefile",
            "--name=SecureBrowserInstaller",
            "--add-data=installer.py:.",
            "--add-data=secure_browser.py:.",
            "--add-data=config.json:.",
            "installer.py"
        ]
        subprocess.run(cmd, check=True)
        
        # Move the installer to the dist directory
        os.makedirs("dist", exist_ok=True)
        shutil.move("dist/SecureBrowserInstaller", "dist")
        
    else:
        # Create a Linux executable
        cmd = [
            "pyinstaller",
            "--onefile",
            "--name=SecureBrowserInstaller",
            "--add-data=installer.py:.",
            "--add-data=secure_browser.py:.",
            "--add-data=config.json:.",
            "installer.py"
        ]
        subprocess.run(cmd, check=True)
        
        # Move the installer to the dist directory
        os.makedirs("dist", exist_ok=True)
        shutil.move("dist/SecureBrowserInstaller", "dist")
    
    # Clean up
    shutil.rmtree(temp_dir)
    
    print("Installer created successfully!")

def main():
    print("Building Secure Exam Browser Installer...")
    
    # Install required packages
    packages = ["pyqt5", "pyqtwebengine", "pyinstaller"]
    
    if platform.system() == "Windows":
        packages.append("pywin32")
    
    subprocess.run([sys.executable, "-m", "pip", "install"] + packages, check=True)
    
    # Create the installer
    create_installer()
    
    print("\nBuild complete!")
    print("Installer is available in the dist directory.")

if __name__ == "__main__":
    main()