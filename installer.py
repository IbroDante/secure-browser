import os
import sys
import shutil
import platform
import getpass
import logging
import subprocess
from PyQt5.QtWidgets import QApplication, QMessageBox, QProgressDialog
from PyQt5.QtCore import Qt

def setup_logging():
    """Setup logging for debugging"""
    log_dir = os.path.join(os.path.dirname(sys.executable), "logs")
    try:
        os.makedirs(log_dir, exist_ok=True)
    except Exception as e:
        print(f"Warning: Could not create log directory: {e}")
        logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
        return
    logging.basicConfig(
        filename=os.path.join(log_dir, f"installer_{getpass.getuser()}_{platform.system()}.log"),
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    logging.info("Starting installer")

class SecureBrowserInstaller:
    def __init__(self):
        self.os_name = platform.system()
        self.install_dir = self.get_install_dir()
        self.current_user = getpass.getuser()
        setup_logging()
        logging.info(f"Initialized installer for {self.os_name}, installing to {self.install_dir}")
        self.app = QApplication(sys.argv) if self.os_name == "Windows" else None
        self.progress = None

    def get_install_dir(self):
        """Determine the installation directory based on OS"""
        if self.os_name == "Windows":
            return os.path.join(os.environ["ProgramFiles"], "SecureExamBrowser")
        elif self.os_name == "Darwin":  # macOS
            return "/Applications/SecureExamBrowser.app/Contents/MacOS"
        else:  # Linux
            return "/opt/SecureExamBrowser"

    def get_bundled_file_path(self, filename):
        """Get the path to a bundled file in a PyInstaller-frozen environment"""
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, filename)
        else:
            return filename

    def check_write_permission(self, directory):
        """Check if the directory is writable"""
        try:
            test_file = os.path.join(directory, ".test_write")
            with open(test_file, "w") as f:
                f.write("test")
            os.remove(test_file)
            return True
        except (PermissionError, OSError):
            return False

    def ensure_directory(self, directory):
        """Ensure directory exists with appropriate permissions"""
        if os.path.exists(directory):
            if not self.check_write_permission(directory):
                raise PermissionError(f"No write permission for {directory}")
            return
        
        if self.os_name == "Darwin":
            try:
                subprocess.run(["sudo", "mkdir", "-p", directory], check=True, capture_output=True, text=True)
                subprocess.run(["sudo", "chmod", "755", directory], check=True, capture_output=True, text=True)
                logging.info(f"Created directory with sudo: {directory}")
            except subprocess.CalledProcessError as e:
                logging.error(f"Failed to create directory with sudo: {e.stderr}")
                raise PermissionError(f"Failed to create directory {directory}: {e.stderr}")
        else:
            try:
                os.makedirs(directory, exist_ok=True)
                logging.info(f"Created directory: {directory}")
            except PermissionError as e:
                logging.error(f"Permission denied creating directory: {e}")
                raise

    def install_browser(self):
        """Install the browser application with detailed progress feedback"""
        print("Starting installation of Secure Exam Browser...")
        logging.info("Starting browser installation")
    
        # Initialize progress dialog
        if self.os_name == "Windows" and self.app:
            self.progress = QProgressDialog("Installing Secure Exam Browser...", "Cancel", 0, 4, None)
            self.progress.setWindowTitle("Installation Progress")
            self.progress.setWindowModality(Qt.WindowModal)
            self.progress.setAutoClose(True)
            self.progress.show()
            self.app.processEvents()
    
        # Step 1: Verify bundled files
        self.progress.setLabelText("Verifying bundled files...")
        self.progress.setValue(0)
        self.app.processEvents() if self.app else None
        logging.info("Verifying bundled files")
        files_to_copy = [
            "SecureExamBrowser" if self.os_name != "Windows" else "SecureExamBrowser.exe",
            "config.json"
        ]
        for file in files_to_copy:
            src_path = self.get_bundled_file_path(file)
            if not os.path.exists(src_path):
                error_msg = f"File not found: {src_path}"
                logging.error(error_msg)
                raise FileNotFoundError(error_msg)
            logging.info(f"Verified file: {src_path}")
        
        # Step 2: Create installation directory
        self.progress.setLabelText("Creating installation directory...")
        self.progress.setValue(1)
        self.app.processEvents() if self.app else None
        logging.info(f"Creating installation directory: {self.install_dir}")
        try:
            self.ensure_directory(self.install_dir)
            logging.info(f"Successfully created/verified directory: {self.install_dir}")
        except PermissionError as e:
            error_msg = f"Permission denied creating directory {self.install_dir}. Please run as Administrator on Windows."
            logging.error(error_msg)
            raise PermissionError(error_msg)
    
        # Step 3: Copy files
        self.progress.setLabelText("Copying application files...")
        self.progress.setValue(2)
        self.app.processEvents() if self.app else None
        logging.info("Copying application files")
        for file in files_to_copy:
            try:
                if self.os_name == "Darwin":
                    subprocess.run(["sudo", "cp", self.get_bundled_file_path(file), self.install_dir], check=True, capture_output=True, text=True)
                    logging.info(f"Copied {file} to {self.install_dir} with sudo")
                else:
                    shutil.copy(self.get_bundled_file_path(file), self.install_dir)
                    logging.info(f"Copied {file} to {self.install_dir}")
            except (subprocess.CalledProcessError, OSError) as e:
                error_msg = f"Failed to copy {file}: {str(e)}"
                logging.error(error_msg)
                raise
    
        # Step 4: Create desktop shortcut
        self.progress.setLabelText("Creating desktop shortcut...")
        self.progress.setValue(3)
        self.app.processEvents() if self.app else None
        logging.info("Creating desktop shortcut")
        try:
            if self.os_name == "Windows":
                self.create_windows_shortcut()
            elif self.os_name == "Darwin":
                self.create_macos_shortcut()
            else:
                self.create_linux_shortcut()
            logging.info("Desktop shortcut created successfully")
        except Exception as e:
            error_msg = f"Failed to create shortcut: {str(e)}"
            logging.error(error_msg)
            raise
    
        self.progress.setValue(4)
        self.app.processEvents() if self.app else None
        print("Installation completed successfully!")
        logging.info("Installation completed successfully")

    def create_shortcut(self):
        """Create a desktop shortcut for the browser"""
        if self.os_name == "Windows":
            self.create_windows_shortcut()
        elif self.os_name == "Darwin":
            self.create_macos_shortcut()
        else:
            self.create_linux_shortcut()

    def create_windows_shortcut(self):
        """Create a desktop shortcut on Windows"""
        try:
            import win32com.client
            desktop = os.path.join(os.path.join(os.environ["USERPROFILE"]), 'Desktop')
            shortcut_path = os.path.join(desktop, "Secure Exam Browser.lnk")
            
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = os.path.join(self.install_dir, "SecureExamBrowser.exe")
            shortcut.WorkingDirectory = self.install_dir
            shortcut.IconLocation = os.path.join(self.install_dir, "SecureExamBrowser.exe,0")
            shortcut.save()
            print("Desktop shortcut created.")
            logging.info("Desktop shortcut created")
        except Exception as e:
            logging.error(f"Failed to create Windows shortcut: {e}")
            raise

    def create_macos_shortcut(self):
        """Create a desktop shortcut on macOS"""
        try:
            app_dir = "/Applications/SecureExamBrowser.app"
            contents_dir = os.path.join(app_dir, "Contents")
            macos_dir = os.path.join(contents_dir, "MacOS")
            resources_dir = os.path.join(contents_dir, "Resources")
            
            self.ensure_directory(contents_dir)
            self.ensure_directory(macos_dir)
            self.ensure_directory(resources_dir)
            
            # Copy the executable and config
            subprocess.run(["sudo", "cp", os.path.join(self.install_dir, "SecureExamBrowser"), macos_dir], check=True, capture_output=True, text=True)
            subprocess.run(["sudo", "cp", os.path.join(self.install_dir, "config.json"), macos_dir], check=True, capture_output=True, text=True)
            
            # Create Info.plist
            info_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.org/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>SecureExamBrowser</string>
    <key>CFBundleIdentifier</key>
    <string>com.example.SecureExamBrowser</string>
    <key>CFBundleName</key>
    <string>Secure Exam Browser</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>LSUIElement</key>
    <true/>
</dict>
</plist>"""
            
            try:
                with open(os.path.join(contents_dir, "Info.plist"), "w") as f:
                    f.write(info_plist)
                subprocess.run(["sudo", "chmod", "644", os.path.join(contents_dir, "Info.plist")], check=True, capture_output=True, text=True)
                logging.info("macOS app bundle created")
                print("macOS app bundle created.")
            except (PermissionError, subprocess.CalledProcessError) as e:
                logging.error(f"Failed to create Info.plist: {e}")
                raise
        except Exception as e:
            logging.error(f"Failed to create macOS shortcut: {e}")
            raise

    def create_linux_shortcut(self):
        """Create a desktop shortcut on Linux"""
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            shortcut_path = os.path.join(desktop, "secure-exam-browser.desktop")
            
            with open(shortcut_path, "w") as f:
                f.write(f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Secure Exam Browser
Comment=A secure web browser for exams
Exec={self.install_dir}/SecureExamBrowser
Icon=web-browser
Terminal=false
Categories=Network;WebBrowser;
""")
            
            os.chmod(shortcut_path, 0o755)
            print("Desktop shortcut created.")
            logging.info("Desktop shortcut created")
        except Exception as e:
            logging.error(f"Failed to create Linux shortcut: {e}")
            raise

    def show_message(self, title, message, icon=QMessageBox.Information):
        """Show a message box on Windows"""
        if self.os_name == "Windows" and self.app:
            msg = QMessageBox()
            msg.setWindowTitle(title)
            msg.setText(message)
            msg.setIcon(icon)
            msg.exec_()

    def run(self):
        """Run the installation process"""
        print("Secure Exam Browser Installer")
        print("============================")
        print(f"Operating System: {self.os_name}")
        print(f"Installation Directory: {self.install_dir}")
        print()
        logging.info(f"Running installer on {self.os_name}, target directory: {self.install_dir}")
        
        try:
            self.install_browser()
            self.show_message("Installation Complete", 
                            "Secure Exam Browser has been installed successfully!\n"
                            "You can now run it from the desktop shortcut.")
            print("\nInstallation complete!")
            print("You can now run the Secure Exam Browser from your desktop.")
            print("\nTo use the browser:")
            print("1. Launch 'Secure Exam Browser' from the desktop shortcut")
            print("2. Enter the exam server IP and port (e.g., 192.168.0.1:8000)")
            print("3. Press Enter or click 'Go' to start the exam")
            print("\nTo exit, press Alt+F4 (Windows) or Cmd+Q (macOS) and enter the password 'admin123'")
            logging.info("Installation complete")
        except Exception as e:
            error_msg = f"An error occurred during installation: {str(e)}\nPlease run as Administrator on Windows, or contact support."
            logging.error(error_msg)
            self.show_message("Installation Failed", error_msg, QMessageBox.Critical)
            raise
        finally:
            if self.progress:
                self.progress.close()

if __name__ == "__main__":
    try:
        installer = SecureBrowserInstaller()
        installer.run()
    except Exception as e:
        print(f"Installation failed: {e}")
        logging.error(f"Installation failed: {e}")
        sys.exit(1)