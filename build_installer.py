#build_installer.py

import os
import sys
import subprocess
import platform
import shutil
import tempfile
import logging
import venv
import time

def setup_logging():
    """Setup logging for debugging"""
    logging.basicConfig(
        filename="build_installer.log",
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    logging.info("Starting build process")

def create_executables():
    """Create browser and installer executables"""
    logging.info("Creating browser and installer executables...")
    print("Creating browser and installer executables...")
    
    # Verify required files exist
    required_files = ["installer.py", "secure_browser.py", "config.json"]
    for file in required_files:
        if not os.path.exists(file):
            logging.error(f"Required file {file} not found")
            raise FileNotFoundError(f"Required file {file} not found")
    
    # Create a temporary directory for building
    temp_dir = tempfile.mkdtemp()
    try:
        # Copy required files to the temporary directory
        for file in required_files:
            shutil.copy(file, temp_dir)
            logging.info(f"Copied {file} to temporary directory: {temp_dir}")
        
        # Create a virtual environment
        venv_path = os.path.join(temp_dir, "venv")
        print("Creating virtual environment...")
        logging.info("Creating virtual environment")
        try:
            venv.create(venv_path, with_pip=True)
        except Exception as e:
            logging.error(f"Failed to create virtual environment: {e}")
            raise RuntimeError(f"Failed to create virtual environment: {e}")
        
        # Determine paths for Python and pip in the virtual environment
        python_exe = os.path.join(venv_path, "Scripts", "python.exe")
        pip_exe = os.path.join(venv_path, "Scripts", "pip.exe")
        pyinstaller_exe = os.path.join(venv_path, "Scripts", "pyinstaller.exe")
        
        # Install required packages with cache
        print("Installing required packages...")
        logging.info("Installing required packages")
        packages = [
            "pyqt5==5.15.10",
            "pyqtwebengine==5.15.6",
            "pyinstaller==6.10.0",
            "pywin32==306"
        ]
        cache_dir = os.path.join(tempfile.gettempdir(), "pip_cache")
        os.makedirs(cache_dir, exist_ok=True)
        try:
            result = subprocess.run(
                [pip_exe, "install", "--no-warn-script-location", "--cache-dir", cache_dir] + packages,
                check=True,
                capture_output=True,
                text=True
            )
            logging.info("Required packages installed successfully")
            logging.debug(f"pip install output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to install packages: {e.stderr}")
            raise RuntimeError(f"Failed to install packages: {e.stderr}")
        
        # Change to the temporary directory
        original_dir = os.getcwd()
        os.chdir(temp_dir)
        logging.info(f"Changed to temporary directory: {temp_dir}")
        
        # Build SecureExamBrowser
        browser_cmd = [
            pyinstaller_exe,
            "--onefile",
            "--windowed",
            "--name=SecureExamBrowser",
            "--add-data=config.json;.",
            "--noconfirm",
            "--clean",
            "--hidden-import=PyQt5.QtWidgets",
            "--hidden-import=PyQt5.QtWebEngineWidgets",
            "--hidden-import=PyQt5.QtWebChannel",
            "--hidden-import=PyQt5.QtCore",
            "--hidden-import=PyQt5.sip",
            "--hidden-import=PyQt5.QtWebEngineCore",
            "--hidden-import=PyQt5.QtNetwork",
            "--hidden-import=win32com",
            "--exclude-module=PyQt5.QtBluetooth",
            "--exclude-module=PyQt5.QtDesigner",
            "--exclude-module=PyQt5.QtTest",
            "--exclude-module=PyQt5.QtXml",
            "--exclude-module=PyQt5.QtDBus",
            "--icon=icon.ico" if os.path.exists("icon.ico") else "",
            "secure_browser.py"
        ]
        browser_cmd = [arg for arg in browser_cmd if arg]
        print("Building SecureExamBrowser:", " ".join(browser_cmd))
        logging.info(f"Building SecureExamBrowser: {' '.join(browser_cmd)}")
        try:
            result = subprocess.run(browser_cmd, check=True, capture_output=True, text=True)
            logging.info("SecureExamBrowser built successfully")
            logging.debug(f"PyInstaller output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to build SecureExamBrowser: {e.stderr}")
            raise RuntimeError(f"Failed to build SecureExamBrowser: {e.stderr}")
        
        # Move SecureExamBrowser to temporary directory root with retry
        browser_exe = "SecureExamBrowser.exe"
        for _ in range(3):  # Retry up to 3 times
            try:
                shutil.move(os.path.join("dist", browser_exe), temp_dir)
                logging.info(f"Moved {browser_exe} to {temp_dir}")
                break
            except PermissionError as e:
                logging.warning(f"Retrying move of {browser_exe} due to: {e}")
                time.sleep(1)  # Wait briefly before retrying
        else:
            logging.error(f"Failed to move {browser_exe} after retries")
            raise RuntimeError(f"Failed to move {browser_exe} after retries")
        
        # Build SecureBrowserInstaller
        installer_cmd = [
            pyinstaller_exe,
            "--onefile",
            "--name=SecureBrowserInstaller",
            f"--add-data={browser_exe};.",
            "--add-data=config.json;.",
            "--noconfirm",
            "--clean",
            "--hidden-import=PyQt5.QtWidgets",
            "--hidden-import=PyQt5.QtWebEngineWidgets",
            "--hidden-import=PyQt5.QtWebChannel",
            "--hidden-import=PyQt5.QtCore",
            "--hidden-import=PyQt5.sip",
            "--hidden-import=PyQt5.QtWebEngineCore",
            "--hidden-import=PyQt5.QtNetwork",
            "--hidden-import=win32com",
            "--exclude-module=PyQt5.QtBluetooth",
            "--exclude-module=PyQt5.QtDesigner",
            "--exclude-module=PyQt5.QtTest",
            "--exclude-module=PyQt5.QtXml",
            "--exclude-module=PyQt5.QtDBus",
            "--uac-admin",
            "--icon=icon.ico" if os.path.exists("icon.ico") else "",
            "installer.py"
        ]
        installer_cmd = [arg for arg in installer_cmd if arg]
        print("Building SecureBrowserInstaller:", " ".join(installer_cmd))
        logging.info(f"Building SecureBrowserInstaller: {' '.join(installer_cmd)}")
        try:
            result = subprocess.run(installer_cmd, check=True, capture_output=True, text=True)
            logging.info("SecureBrowserInstaller built successfully")
            logging.debug(f"PyInstaller output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to build SecureBrowserInstaller: {e.stderr}")
            raise RuntimeError(f"Failed to build SecureBrowserInstaller: {e.stderr}")
        
        # Move executables to the dist directory with retry
        os.makedirs(os.path.join(original_dir, "dist"), exist_ok=True)
        for exe in ["SecureBrowserInstaller.exe", browser_exe]:
            for _ in range(3):  # Retry up to 3 times
                try:
                    src = os.path.join(temp_dir, "dist", exe) if exe == "SecureBrowserInstaller.exe" else os.path.join(temp_dir, exe)
                    shutil.move(src, os.path.join(original_dir, "dist", exe))
                    logging.info(f"Moved {exe} to dist directory")
                    break
                except PermissionError as e:
                    logging.warning(f"Retrying move of {exe} due to: {e}")
                    time.sleep(1)  # Wait briefly before retrying
            else:
                logging.error(f"Failed to move {exe} after retries")
                raise RuntimeError(f"Failed to move {exe} after retries")
        
        # Return to the original directory
        os.chdir(original_dir)
        logging.info(f"Returned to original directory: {original_dir}")
    
    finally:
        # Clean up temporary directory with retry
        for _ in range(3):  # Retry up to 3 times
            try:
                shutil.rmtree(temp_dir, ignore_errors=False)
                logging.info(f"Cleaned up temporary directory: {temp_dir}")
                break
            except PermissionError as e:
                logging.warning(f"Retrying cleanup of {temp_dir} due to: {e}")
                time.sleep(1)  # Wait briefly before retrying
        else:
            logging.warning(f"Failed to clean up {temp_dir}, may need manual deletion")

    print("Executables created successfully!")
    logging.info("Executables created successfully")

def main():
    setup_logging()
    print("Building Secure Exam Browser Installer...")
    logging.info("Building Secure Exam Browser Installer")
    
    # Create a persistent cache directory for pip
    cache_dir = os.path.join(tempfile.gettempdir(), "pip_cache")
    os.makedirs(cache_dir, exist_ok=True)
    
    # Check if dependencies are installed globally
    try:
        import PyQt5, PyQt5.QtWebEngineWidgets, pyinstaller, win32com
        print("Dependencies found globally, skipping virtual environment...")
        logging.info("Dependencies found globally, skipping virtual environment")
        create_executables()
    except ImportError:
        # Create a virtual environment
        venv_path = os.path.join(tempfile.gettempdir(), "build_venv")
        print("Creating build virtual environment...")
        logging.info("Creating build virtual environment")
        try:
            venv.create(venv_path, with_pip=True)
        except Exception as e:
            logging.error(f"Failed to create virtual environment: {e}")
            raise RuntimeError(f"Failed to create virtual environment: {e}")
        
        # Install PyInstaller in the virtual environment
        pip_exe = os.path.join(venv_path, "Scripts", "pip.exe")
        print("Installing PyInstaller...")
        logging.info("Installing PyInstaller")
        try:
            result = subprocess.run(
                [pip_exe, "install", "--no-warn-script-location", "--cache-dir", cache_dir, "pyinstaller==6.10.0"],
                check=True,
                capture_output=True,
                text=True
            )
            logging.info("PyInstaller installed successfully")
            logging.debug(f"pip install output: {result.stdout}")
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to install PyInstaller: {e.stderr}")
            raise RuntimeError(f"Failed to install PyInstaller: {e.stderr}")
        
        # Create the executables
        try:
            create_executables()
        finally:
            # Clean up virtual environment with retry
            for _ in range(3):  # Retry up to 3 times
                try:
                    shutil.rmtree(venv_path, ignore_errors=False)
                    logging.info("Cleaned up build virtual environment")
                    break
                except PermissionError as e:
                    logging.warning(f"Retrying cleanup of {venv_path} due to: {e}")
                    time.sleep(1)  # Wait briefly before retrying
            else:
                logging.warning(f"Failed to clean up {venv_path}, may need manual deletion")
    
    print("\nBuild complete!")
    print("Executables are available in the dist directory.")
    logging.info("Build complete, executables available in dist directory")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.error(f"Build failed: {e}")
        print(f"Build failed: {e}")
        sys.exit(1)