# -*- coding: utf-8 -*-
import telebot
from telebot import types
import subprocess
import os
import zipfile
import tempfile
import shutil
import time
import psutil
import json
import threading
import re
import uuid
import sys
import atexit
import signal
import html
import ast
import importlib.util
from datetime import datetime, timedelta
from flask import Flask
from threading import Thread

# ==================== CUSTOM BUTTON CLASSES ====================
class CustomKeyboardButton(types.KeyboardButton):
    def __init__(self, text, style=None, icon_custom_emoji_id=None, **kwargs):
        super().__init__(text, **kwargs)
        self.style = style
        self.icon_custom_emoji_id = icon_custom_emoji_id

    def to_dict(self):
        d = super().to_dict()
        if self.style:
            d['style'] = self.style
        if self.icon_custom_emoji_id:
            d['icon_custom_emoji_id'] = str(self.icon_custom_emoji_id)
        return d

class CustomInlineKeyboardButton(types.InlineKeyboardButton):
    def __init__(self, text, style=None, icon_custom_emoji_id=None, **kwargs):
        super().__init__(text, **kwargs)
        self.style = style
        self.icon_custom_emoji_id = icon_custom_emoji_id

    def to_dict(self):
        d = super().to_dict()
        if self.style:
            d['style'] = self.style
        if self.icon_custom_emoji_id:
            d['icon_custom_emoji_id'] = str(self.icon_custom_emoji_id)
        return d

# ==================== CUSTOM EMOJI TAGS ====================
CE_CROWN = '<tg-emoji emoji-id="5769547529993588669">👑</tg-emoji>'
CE_DIAMOND = '<tg-emoji emoji-id="5767137507879685567">💎</tg-emoji>'
CE_LIGHTNING = '<tg-emoji emoji-id="5987803826512466184">⚡</tg-emoji>'
CE_CHECK = '<tg-emoji emoji-id="6030437742066798869">✅</tg-emoji>'
CE_CROSS = '<tg-emoji emoji-id="6030331836763213973">❌</tg-emoji>'
CE_SPARKLE = '<tg-emoji emoji-id="5987715818337603766">✨</tg-emoji>'
CE_STAR = '<tg-emoji emoji-id="6032819460346220361">⭐</tg-emoji>'
CE_STOP = '<tg-emoji emoji-id="6267262260243076354">🛑</tg-emoji>'
CE_PLAY = '<tg-emoji emoji-id="6266829404849050968">▶️</tg-emoji>'
CE_LOCK = '<tg-emoji emoji-id="6282846669335702032">🔒</tg-emoji>'
CE_UNLOCK = '<tg-emoji emoji-id="6028551194861899805">🛡</tg-emoji>'
CE_BELL = '<tg-emoji emoji-id="6264510702329797113">🔔</tg-emoji>'
CE_BROADCAST = '<tg-emoji emoji-id="5780405967527089720">📢</tg-emoji>'
CE_PACKAGE = '<tg-emoji emoji-id="6269214795325510848">📦</tg-emoji>'
CE_GREEN = '<tg-emoji emoji-id="6028220478085140634">🟢</tg-emoji>'
CE_RED = '<tg-emoji emoji-id="6030331836763213973">🔴</tg-emoji>'
CE_ID = '<tg-emoji emoji-id="6035239240625820254">🆔</tg-emoji>'
CE_TIMER = '<tg-emoji emoji-id="6267229004311303657">⌛</tg-emoji>'
CE_STATS = '<tg-emoji emoji-id="6033118016407868078">📊</tg-emoji>'
CE_MAIL = '<tg-emoji emoji-id="6264777724741556322">✉️</tg-emoji>'
CE_HELP = '<tg-emoji emoji-id="6282525354242348869">❓</tg-emoji>'
CE_ROCKET = '<tg-emoji emoji-id="5780773956030043338">🚀</tg-emoji>'
CE_PIN = '<tg-emoji emoji-id="6267172559851099903">📌</tg-emoji>'
CE_WARN = '<tg-emoji emoji-id="6267039884016358504">⚠️</tg-emoji>'
CE_SKULL = '<tg-emoji emoji-id="6035142758480482309">💀</tg-emoji>'
CE_GLOBE = '<tg-emoji emoji-id="6028126693179264852">🌐</tg-emoji>'

# ==================== CONFIG ====================
TOKEN = '9216088989:AAFwiSBfG_TXJFaISWtlgfVk46RJTAmv6f4'
OWNER_ID = 7097654045
ADMIN_IDS = {7097654045}

def is_admin_user(user_id):
    return user_id == OWNER_ID or user_id in ADMIN_IDS

CHANNELS_FILE = 'force_channels.json'
USERS_DATA_FILE = 'users_db.json'
PLANS_FILE = 'plans_file.json'
REDEEM_CODES_FILE = 'redeem_codes.json'
BANNED_USERS_FILE = 'banned_users.json'
SETTINGS_FILE = 'bot_settings.json'

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    default_settings = {
        "upi_id": "aryanyt321@fam",
        "upload_channel": -1003673905436
    }
    save_settings(default_settings)
    return default_settings

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=4)
    except Exception as e:
        print(f"Error saving settings: {e}")

BOT_SETTINGS = load_settings()

def load_force_channels():
    if os.path.exists(CHANNELS_FILE):
        try:
            with open(CHANNELS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    default_channels = []
    save_force_channels(default_channels)
    return default_channels

def save_force_channels(channels):
    try:
        with open(CHANNELS_FILE, 'w', encoding='utf-8') as f:
            json.dump(channels, f, indent=4)
    except Exception as e:
        print(f"Error saving force channels: {e}")

FORCE_CHANNELS = load_force_channels()

# ==================== DATABASE & MANAGEMENT ====================
def load_db():
    if os.path.exists(USERS_DATA_FILE):
        try:
            with open(USERS_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {}

def save_db(data):
    try:
        with open(USERS_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving users db: {e}")

def load_plans():
    if os.path.exists(PLANS_FILE):
        try:
            with open(PLANS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    default_plans = [
        {"id": "day_pack", "name": "1 Day Pack", "price": "₹20 / $0.25", "days": 1},
        {"id": "week_pack", "name": "7 Days Pack", "price": "₹100 / $1.20", "days": 7},
        {"id": "month_pack", "name": "30 Days Pack", "price": "₹300 / $3.50", "days": 30}
    ]
    save_plans(default_plans)
    return default_plans

def save_plans(plans):
    try:
        with open(PLANS_FILE, 'w', encoding='utf-8') as f:
            json.dump(plans, f, indent=4)
    except Exception as e:
        print(f"Error saving plans: {e}")

def load_redeem_codes():
    if os.path.exists(REDEEM_CODES_FILE):
        try:
            with open(REDEEM_CODES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {}

def save_redeem_codes(codes):
    try:
        with open(REDEEM_CODES_FILE, 'w', encoding='utf-8') as f:
            json.dump(codes, f, indent=4)
    except Exception as e:
        print(f"Error saving redeem codes: {e}")

def load_banned_users():
    if os.path.exists(BANNED_USERS_FILE):
        try:
            with open(BANNED_USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return []

def save_banned_users(banned_list):
    try:
        with open(BANNED_USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(banned_list, f, indent=4)
    except Exception as e:
        print(f"Error saving banned users: {e}")

USERS_DB = load_db()
PLANS = load_plans()
REDEEM_CODES = load_redeem_codes()
BANNED_USERS = load_banned_users()

def is_user_banned(user_id):
    return user_id in BANNED_USERS or str(user_id) in [str(x) for x in BANNED_USERS]

def is_user_premium(user_id):
    if is_admin_user(user_id):
        return True
    str_uid = str(user_id)
    if str_uid in USERS_DB:
        expiry = USERS_DB[str_uid].get("premium_expiry")
        if expiry:
            try:
                exp_date = datetime.fromisoformat(expiry)
                if datetime.now() < exp_date:
                    return True
                else:
                    USERS_DB[str_uid]["premium_expiry"] = None
                    save_db(USERS_DB)
            except:
                pass
    return False

# ==================== SETUP ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'user_scripts')
os.makedirs(UPLOAD_DIR, exist_ok=True)

def cleanup_orphaned_processes():
    for root, dirs, files in os.walk(UPLOAD_DIR):
        for file in files:
            if file.endswith('.pid'):
                pid_path = os.path.join(root, file)
                try:
                    with open(pid_path, 'r') as f:
                        pid = int(f.read().strip())
                    try:
                        parent = psutil.Process(pid)
                        children = parent.children(recursive=True)
                        for child in children:
                            child.kill()
                        parent.kill()
                    except psutil.NoSuchProcess:
                        pass
                except Exception:
                    pass
                finally:
                    if os.path.exists(pid_path):
                        try:
                            os.remove(pid_path)
                        except:
                            pass

cleanup_orphaned_processes()

running_scripts = {}
bot_locked = False
user_temp_data = {}
pending_files = {}
screenshot_waiting = {}
reject_waiting = {}
admin_temp_state = {}

bot = telebot.TeleBot(TOKEN, parse_mode=None)

# ==================== FLASK KEEP ALIVE ====================
flask_app = Flask('')

@flask_app.route('/')
def home():
    return "Bot is Running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    flask_app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_flask)
    t.daemon = True
    t.start()

# ==================== SAFE FUNCTIONS ====================
def safe_send(chat_id, text, reply_markup=None, parse_mode='HTML'):
    try:
        return bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception as e:
        print(f"Send error: {e}")
        return None

def safe_edit(chat_id, msg_id, text, reply_markup=None, parse_mode='HTML'):
    try:
        return bot.edit_message_text(text, chat_id, msg_id, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception as e:
        print(f"Edit error: {e}")
        return None

def safe_callback(call_id, text=None, show_alert=False):
    try:
        if text:
            bot.answer_callback_query(call_id, text, show_alert=show_alert)
        else:
            bot.answer_callback_query(call_id)
    except:
        pass

MENU_COMMANDS = [
    'UPLOAD FILE', 'MY SCRIPTS', 'INSTALL MODULE', 'STATS',
    'BOT SPEED', 'HELP', 'BUY PREMIUM', 'REDEEM CODE', 'SETTINGS & ADMIN', 'ADMIN PANEL'
]

def route_menu_command(message):
    text = message.text.strip() if message.text else ""
    if text == 'UPLOAD FILE':
        upload_prompt(message)
    elif text == 'MY SCRIPTS':
        list_scripts(message)
    elif text == 'INSTALL MODULE':
        install_module_prompt(message)
    elif text == 'STATS':
        show_stats(message)
    elif text == 'BOT SPEED':
        bot_speed(message)
    elif text == 'HELP':
        show_help(message)
    elif text == 'BUY PREMIUM':
        show_buy_premium(message)
    elif text == 'REDEEM CODE':
        redeem_code_prompt(message)
    elif text in ['SETTINGS & ADMIN', 'ADMIN PANEL']:
        admin_panel(message)
    elif text.startswith('/start'):
        send_welcome(message)
    elif text.startswith('/owner'):
        owner_cmd(message)

def is_cancel_command(message):
    if not message.text:
        return False
    text = message.text.strip()
    if text.lower() == '/cancel' or text in MENU_COMMANDS or text.startswith('/start') or text.startswith('/owner'):
        return True
    return False

# ==================== AUTO MODULE DOWNLOADER ====================
IMPORT_TO_PIP_MAP = {
    "PIL": "pillow",
    "cv2": "opencv-python",
    "bs4": "beautifulsoup4",
    "telebot": "pyTelegramBotAPI",
    "telegram": "python-telegram-bot",
    "dotenv": "python-dotenv",
    "yaml": "PyYAML",
    "sklearn": "scikit-learn",
    "skimage": "scikit-image",
    "Crypto": "pycryptodome",
    "Cryptodome": "pycryptodome",
    "dateutil": "python-dateutil",
    "serial": "pyserial",
    "usb": "pyusb",
    "fitz": "PyMuPDF",
    "docx": "python-docx",
    "pptx": "python-pptx",
    "openpyxl": "openpyxl",
    "magic": "python-magic",
    "jose": "python-jose",
    "jwt": "PyJWT",
    "attr": "attrs",
    "gi": "PyGObject",
    "wx": "wxPython",
    "pyaudio": "PyAudio",
    "pynput": "pynput",
    "pyautogui": "PyAutoGUI",
    "playwright": "playwright",
    "selenium": "selenium",
    "aiosqlite": "aiosqlite",
    "motor": "motor",
    "pymongo": "pymongo",
    "redis": "redis",
    "flask_cors": "Flask-Cors",
}

STDLIB_MODULES = set(getattr(sys, "stdlib_module_names", ()))

def map_import_to_pip(module_name: str) -> str:
    root_name = module_name.split('.')[0].strip()
    return IMPORT_TO_PIP_MAP.get(root_name, root_name)

def is_module_installed(module_name: str) -> bool:
    root_name = module_name.split('.')[0].strip()
    if not root_name:
        return True
    if root_name in STDLIB_MODULES:
        return True
    try:
        return importlib.util.find_spec(root_name) is not None
    except Exception:
        return False

def extract_imports_from_file(py_file_path: str) -> set:
    imports = set()
    try:
        with open(py_file_path, 'r', encoding='utf-8', errors='ignore') as f:
            source = f.read()
        tree = ast.parse(source, filename=py_file_path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name:
                        imports.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    imports.add(node.module.split('.')[0])
    except Exception as e:
        print(f"AST import scan failed for {py_file_path}: {e}")
    return imports

def install_single_module_silent(pip_name: str, timeout: int = 90) -> tuple:
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check', pip_name],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return (result.returncode == 0), (result.stderr or result.stdout or "").strip()
    except Exception as e:
        return False, str(e)

def auto_install_modules_from_paths(py_paths: list, notify_chat_id: int = None) -> dict:
    """Scans list of .py file paths, installs missing modules, and returns summary dict."""
    detected_roots = set()
    for path in py_paths:
        if os.path.exists(path) and path.endswith('.py'):
            detected_roots.update(extract_imports_from_file(path))

    missing_pip_pkgs = []
    seen_pip = set()

    for root_mod in sorted(detected_roots):
        if is_module_installed(root_mod):
            continue
        pip_pkg = map_import_to_pip(root_mod)
        if pip_pkg and pip_pkg not in seen_pip:
            seen_pip.add(pip_pkg)
            missing_pip_pkgs.append(pip_pkg)

    installed = []
    failed = []

    if not missing_pip_pkgs:
        return {"installed": installed, "failed": failed}

    status_msg = None
    if notify_chat_id:
        pkg_list_str = ", ".join(f"<code>{html.escape(p)}</code>" for p in missing_pip_pkgs)
        status_msg = safe_send(
            notify_chat_id,
            f"{CE_PACKAGE} <b>Auto Module Downloader</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Missing modules detected: {pkg_list_str}\n"
            f"{CE_TIMER} Installing automatically..."
        )

    for pkg in missing_pip_pkgs:
        ok, err_msg = install_single_module_silent(pkg)
        if ok:
            installed.append(pkg)
        else:
            failed.append((pkg, err_msg))

    if notify_chat_id and status_msg:
        lines = [f"{CE_PACKAGE} <b>Auto Module Report</b>", "━━━━━━━━━━━━━━━━━━━━"]
        if installed:
            lines.append(f"{CE_CHECK} Installed: " + ", ".join(f"<code>{html.escape(p)}</code>" for p in installed))
        if failed:
            lines.append(f"{CE_CROSS} Failed: " + ", ".join(f"<code>{html.escape(p)}</code>" for p, _ in failed))
        safe_edit(notify_chat_id, status_msg.message_id, "\n".join(lines))

    return {"installed": installed, "failed": failed}

# ==================== HELPER FUNCTIONS ====================
def get_user_dir(user_id):
    user_dir = os.path.join(UPLOAD_DIR, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

def get_user_scripts(user_id):
    user_dir = get_user_dir(user_id)
    scripts = []
    for f in os.listdir(user_dir):
        if f.endswith(('.py', '.js')):
            scripts.append(f)
    return scripts

def get_user_files_count(user_id):
    user_dir = get_user_dir(user_id)
    count = 0
    for root, dirs, files in os.walk(user_dir):
        count += len([f for f in files if not f.endswith('.log')])
    return count

def get_all_users():
    users = []
    for d in os.listdir(UPLOAD_DIR):
        if os.path.isdir(os.path.join(UPLOAD_DIR, d)) and d.isdigit():
            users.append(int(d))
    return users

def get_total_files_system():
    count = 0
    for root, dirs, files in os.walk(UPLOAD_DIR):
        count += len([f for f in files if not f.endswith('.log')])
    return count

def is_script_running(user_id, script_name):
    key = f"{user_id}_{script_name}"
    if key in running_scripts:
        proc = running_scripts[key].get('process')
        if proc and proc.poll() is None:
            return True
        else:
            del running_scripts[key]
    return False

def stop_script(user_id, script_name):
    key = f"{user_id}_{script_name}"
    user_dir = get_user_dir(user_id)
    pid_path = os.path.join(user_dir, f"{script_name}.pid")

    if key in running_scripts:
        proc = running_scripts[key].get('process')
        if proc:
            try:
                parent = psutil.Process(proc.pid)
                children = parent.children(recursive=True)
                for child in children:
                    child.terminate()
                parent.terminate()
                time.sleep(1)
                for child in children:
                    if child.is_running():
                        child.kill()
                if parent.is_running():
                    parent.kill()
            except:
                pass
        del running_scripts[key]
        if os.path.exists(pid_path):
            try:
                os.remove(pid_path)
            except:
                pass
        return True
    return False

def delete_user_script(user_id, script_name):
    user_dir = get_user_dir(user_id)
    script_path = os.path.join(user_dir, script_name)
    log_path = script_path.replace('.py', '.log').replace('.js', '.log')

    stop_script(user_id, script_name)

    deleted = []
    if os.path.exists(script_path):
        os.remove(script_path)
        deleted.append(script_name)
    if os.path.exists(log_path):
        os.remove(log_path)
    return deleted

def validate_script(script_path):
    if script_path.endswith('.py'):
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                code = f.read()
            compile(code, script_path, 'exec')
            return True, None
        except SyntaxError as e:
            return False, f"Line {e.lineno}: {e.msg}"
    return True, None

def install_package(module_name, chat_id):
    try:
        msg = safe_send(chat_id, f"{CE_PACKAGE} Installing <code>{module_name}</code>...")
        if not msg:
            return False

        pip_pkg = map_import_to_pip(module_name)
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', pip_pkg], capture_output=True, text=True, timeout=90)
        if result.returncode == 0:
            safe_edit(chat_id, msg.message_id, f"{CE_CHECK} Successfully installed: <code>{pip_pkg}</code>")
            r
