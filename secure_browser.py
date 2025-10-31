import sys
import os
import json
import re
import logging
import platform
import time
from PyQt5.QtWidgets import QApplication, QMainWindow, QLineEdit, QPushButton, QVBoxLayout, QWidget, QMessageBox, QInputDialog
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings
from PyQt5.QtCore import QUrl, Qt, QEvent
from PyQt5.QtGui import QIcon
import win32gui
import win32con
import win32api
import win32process

def setup_logging():
    """Setup logging for browser activity"""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"browser_{time.strftime('%Y%m%d_%H%M%S')}.log")
    logging.basicConfig(
        filename=log_file,
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

class SecureWebEngineView(QWebEngineView):
    def __init__(self, parent=None):
        super().__init__(parent)

    def keyPressEvent(self, event):
        """Only allow alphanumeric keys and essential typing keys"""
        key = event.key()
        allowed_keys = (
            list(range(Qt.Key_A, Qt.Key_Z + 1)) +  # A-Z
            list(range(Qt.Key_0, Qt.Key_9 + 1)) +  # 0-9
            [Qt.Key_Period, Qt.Key_Colon, Qt.Key_Slash, Qt.Key_Return]  # For IP/port and submission
        )
        if key in allowed_keys:
            logging.debug(f"Allowed Qt key: {key}")
            super().keyPressEvent(event)
        else:
            logging.info(f"Blocked Qt key: {key}")
            event.ignore()

class SecureBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.is_password_verified = False
        self.init_ui()
        if platform.system() == "Windows" and self.config.get("enable_kiosk_mode", True):
            self.setup_windows_lockdown()
        self.web_view.installEventFilter(self)

    def load_config(self):
        """Load configuration from config.json"""
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        try:
            with open(config_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Failed to load config: {e}")
            return {
                "password": "admin123",
                "allowed_urls": [],
                "initial_url": "https://www.google.com",
                "show_toolbar": False,
                "show_address_bar": True,
                "allow_navigation": True,
                "fullscreen": True,
                "enable_kiosk_mode": True
            }

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle(self.config.get("browser_title", "Secure Exam Browser"))
        self.setWindowIcon(QIcon('icon.ico') if os.path.exists('icon.ico') else QIcon())
        self.setMinimumSize(800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        if self.config.get("show_address_bar", True):
            self.address_bar = QLineEdit()
            self.address_bar.setPlaceholderText("Enter exam server IP and port (e.g., 192.168.0.1:8000)")
            self.address_bar.returnPressed.connect(self.navigate)
            layout.addWidget(self.address_bar)
            if self.config.get("show_toolbar", False):
                go_button = QPushButton("Go")
                go_button.clicked.connect(self.navigate)
                layout.addWidget(go_button)

        self.web_view = SecureWebEngineView(self)
        self.web_view.setContextMenuPolicy(Qt.NoContextMenu)
        settings = self.web_view.settings()
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, False)
        settings.setAttribute(QWebEngineSettings.JavascriptCanAccessClipboard, False)

        initial_url = self.config.get("initial_url", "https://www.google.com")
        self.web_view.setUrl(QUrl(initial_url))
        layout.addWidget(self.web_view)

        if self.config.get("fullscreen", True):
            self.showFullScreen()

    def eventFilter(self, obj, event):
        """Block system-level keyboard combinations except Alt+F4"""
        if event.type() == QEvent.KeyPress:
            blocked_keys = [
                Qt.Key_Escape, Qt.Key_Tab,
                Qt.Key_F1, Qt.Key_F2, Qt.Key_F3, Qt.Key_F5,
                Qt.Key_F6, Qt.Key_F7, Qt.Key_F8, Qt.Key_F9,
                Qt.Key_F10, Qt.Key_F11, Qt.Key_F12,
                Qt.Key_Control, Qt.Key_Meta, Qt.Key_Shift,
                Qt.Key_CapsLock, Qt.Key_NumLock, Qt.Key_ScrollLock,
                Qt.Key_Insert, Qt.Key_Delete, Qt.Key_Home, Qt.Key_End,
                Qt.Key_PageUp, Qt.Key_PageDown, Qt.Key_Pause,
                Qt.Key_Print, Qt.Key_Execute, Qt.Key_SysReq,
                Qt.Key_Menu, Qt.Key_Help, Qt.Key_Super_L, Qt.Key_Super_R,
                Qt.Key_Alt  # Block standalone Alt
            ]
            if event.key() == Qt.Key_F4 and event.modifiers() & Qt.AltModifier:
                logging.debug("Alt+F4 detected, prompting exit")
                self.prompt_exit()
                return True
            if event.key() in blocked_keys:
                logging.info(f"Blocked system key: {event.key()}")
                return True
        return super().eventFilter(obj, event)

    def navigate(self):
        """Navigate to the entered URL"""
        if not self.config.get("allow_navigation", True):
            return
        url = self.address_bar.text().strip()
        allowed_urls = self.config.get("allowed_urls", [])
        if not url:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid server IP and port.")
            logging.warning("Empty URL entered")
            return
        if not url.startswith("http://") and not url.startswith("https://"):
            url = f"http://{url}"
        if allowed_urls:
            allowed = False
            for pattern in allowed_urls:
                if re.match(pattern, url):
                    allowed = True
                    break
            if not allowed:
                QMessageBox.warning(self, "Access Denied", "This URL is not allowed.")
                logging.warning(f"Blocked navigation to unallowed URL: {url}")
                return
        self.web_view.setUrl(QUrl(url))
        logging.info(f"Navigating to: {url}")

    def prompt_exit(self):
        """Prompt for admin password to exit"""
        password, ok = QInputDialog.getText(
            self, "Exit Secure Browser", "Enter admin password to exit:",
            echo=QLineEdit.Password
        )
        if ok and password == self.config.get("password", "admin123"):
            logging.info("Exit authorized, closing browser")
            self.is_password_verified = True
            self.close()
        else:
            logging.warning("Exit attempt with incorrect password")
            QMessageBox.warning(self, "Access Denied", "Incorrect password.")

    def setup_windows_lockdown(self):
        """Apply Windows-specific lockdown settings"""
        try:
            hwnd = win32gui.FindWindow("Shell_TrayWnd", None)
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_HIDE)
                logging.info("Windows taskbar hidden")
            pid = win32process.GetCurrentProcessId()
            handle = win32api.OpenProcess(win32con.PROCESS_SET_INFORMATION, False, pid)
            win32process.SetPriorityClass(handle, win32process.HIGH_PRIORITY_CLASS)
            logging.info("Set high process priority")
        except Exception as e:
            logging.error(f"Failed to apply Windows lockdown: {e}")

    def closeEvent(self, event):
        """Prevent closing unless password is verified"""
        if not self.is_password_verified:
            event.ignore()
            self.prompt_exit()
        else:
            if platform.system() == "Windows":
                hwnd = win32gui.FindWindow("Shell_TrayWnd", None)
                if hwnd:
                    win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
                    logging.info("Windows taskbar restored")
            event.accept()

if __name__ == "__main__":
    setup_logging()
    logging.info("Starting Secure Exam Browser")
    app = QApplication(sys.argv)
    browser = SecureBrowser()
    sys.exit(app.exec_())