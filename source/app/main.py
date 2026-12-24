# -*- coding: utf-8 -*-
"""极域脱控器 主程序（第三步：界面 / 用户协议 / 免责声明 / 老师窗口守护）
v0.2-snapshot 5 · 作者 czy-cmd
"""
import ctypes
from ctypes import wintypes as wt
import os
import sys
import json
import time
import threading
import queue
import subprocess
import tkinter as tk
from tkinter import messagebox, filedialog

APP_VERSION = "v0.2-snapshot 6"
AUTHOR = "czy-cmd"

AGREEMENT_TITLE = "用户协议与免责声明"
AGREEMENT_TEXT = """极域脱控器 用户协议与免责声明

欢迎使用极域脱控器（以下简称「本程序」）。本程序由 czy-cmd（以下简称「作者」）以个人身份开发和维护。在下载、安装、运行或使用本程序之前，请你务必仔细阅读本协议的全部内容。你点击「同意」或实际使用本程序，即表示你已完整阅读、理解并接受本协议的所有条款；如你不同意本协议的任何内容，请点击「不同意」，或直接关闭窗口并删除本程序及其全部文件。本协议是作者与你之间关于本程序达成的完整约定，取代此前就本程序作出的一切口头或书面说明。

一、项目性质

1. 本程序仅为技术参考与学习交流之用，用于研究 Windows 平台下进程注入、接口拦截、窗口管理与输入处理等技术原理。作者不鼓励、不支持，也不参与任何违反法律法规、校纪校规或单位管理制度的行为。

2. 本程序不是任何官方产品的组成部分，与极域课堂管理系统及其他相关软件的开发者、发行者没有任何关联，也未获得其授权或认可。本协议及程序中出现的任何产品名称、商标仅用于说明兼容性或技术背景，其权利归各自所有者所有。

3. 本程序按「现状」提供，作者不保证其功能完整、持续可用或适用于你的具体环境。你应自行评估所在学校、单位或地区的规定是否允许使用此类工具，并自行承担由此产生的一切后果。

4. 本协议中关于程序功能的描述仅用于说明技术实现方式，不构成对任何特定用途的承诺或保证。作者保留随时修改、暂停或终止本程序开发与分发的权利，且无需就此承担任何责任。

二、程序行为说明

1. 本程序的设计目标是：在被控端进程内对屏幕采集与输入控制相关的接口进行拦截，使采集结果保持为冻结画面，并屏蔽部分控制类调用；运行期间不修改网络通信，不中断被控端与教师端的连接，教师端仍显示为在线状态。

2. 本程序不会修改系统关键文件，不会安装驱动，不会写入系统目录，不会修改系统注册表与服务，不会设置开机启动项，不会联网上传任何个人信息或使用数据，也不会删除、加密或损坏你的个人文件。本程序不会损坏电脑。

3. 为达到上述目的，程序会在运行期间向目标进程注入一个动态链接库，并将被控端产生的窗口（包括小窗口与全屏窗口）最小化或隐藏，同时拦截其截屏与输入控制调用，但不会结束极域自身或其他相关进程。这些操作均在内存中完成，程序退出或执行一键卸载后会恢复已修改的调用入口，并清理自身产生的文件。由于操作系统版本、安全软件策略或其他不可预见因素，作者无法保证上述恢复过程在所有环境下都百分之百成功。

4. 本程序不保证与所有杀毒软件、安全软件、游戏反作弊系统或其他具有注入行为的软件兼容。若你的设备存在异常的安全策略、缺少必要的系统组件，可能出现程序无法启动、被拦截或系统提示等情况，这属于常见现象，不代表程序存在恶意行为。

5. 本程序不收集、不保存、不传输你的账号、密码、聊天记录、浏览记录或其他个人隐私信息。程序运行所需的设置仅保存在本机程序同目录下的配置文件中，删除该文件即不再保留任何设置。

三、使用者的义务与责任

1. 你应当在遵守中华人民共和国法律法规以及所在学校、单位规章制度的前提下使用本程序。你不得将本程序用于扰乱正常教学秩序、干扰他人正常学习、破坏考试纪律或其他违规、违法用途。

2. 你应妥善保管本程序及其配置文件，不向无关人员传播。因你主动分享、传播、演示本程序或将其用于不当用途而造成的一切后果，由你自行承担。

3. 你理解并同意：是否使用本程序、如何使用本程序，完全由你自主决定。你应自行判断使用后果，并对使用过程中产生的一切直接或间接后果负责。作者不参与你的使用过程，也无法控制你的使用方式。

4. 你不得将本程序反向工程、二次打包、更换名称后冒用作者名义发布，或以其他方式误导他人认为本程序由官方提供。对于第三方修改或二次分发的版本，作者不提供任何支持，也不承担由此引发的任何问题。

四、免责声明

1. 在适用法律允许的最大范围内，作者不对因使用或无法使用本程序所造成的任何损失承担责任，包括但不限于数据丢失、设备异常、软件冲突、时间损失、学业或纪律处分、名誉损失，以及其他任何直接、间接、附带或后果性损害。

2. 作者不承担任何形式的明示或默示担保，包括但不限于适销性、特定用途适用性、不侵权以及无错误的担保。对于因不可抗力、第三方软件、操作系统更新、安全软件策略调整等原因导致的本程序失效或异常，作者不承担责任。

3. 若你违反本协议或相关法律法规使用本程序，由此产生的一切法律责任与纠纷均由你自行承担，与作者无关。

4. 你理解并同意，使用本程序可能违反你所在学校、单位或地区关于课堂管理软件的管理规定，由此引发的纪律处理、成绩影响、设备管理措施等后果均由你自行承担，作者不承担任何形式的责任。

五、协议的变更与终止

1. 作者有权在不再另行通知的情况下更新本程序及本协议。更新后的协议随程序一并发布，你继续使用即视为接受更新后的内容。

2. 若你不再同意本协议的任何条款，应立即停止使用本程序，并通过程序内的一键卸载功能或手动删除的方式移除本程序及其全部文件。

3. 本协议自你点击「同意」之时起生效，至你停止使用并删除本程序之时终止。

六、其他

1. 本协议的任何条款如被认定为无效或不可执行，不影响其余条款的效力。

2. 本协议的最终解释权在法律允许的范围内归作者所有。

3. 本协议适用中华人民共和国法律。因本协议引起的或与本协议有关的任何争议，双方应友好协商解决；协商不成的，任何一方均可向作者住所地有管辖权的人民法院提起诉讼。

再次提醒：本程序仅为技术参考，程序不会损坏电脑，同时不会对使用后果担责。请在你能够独立判断并承担相应责任的前提下使用。

作者：czy-cmd"""

IS_FROZEN = getattr(sys, "frozen", False)
if IS_FROZEN:
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root
CFG_PATH = os.path.join(APP_DIR, "config.json")
TARGET_EXE = "StudentMain.exe"
SHM_NAME = b"Local\\JY_TK_SHM_V1"
SHM_MAGIC = 0x4B544A59
TRAY_MSG = 0x8001  # WM_APP + 1
WM_HOTKEY = 0x0312
CREATE_NO_WINDOW = 0x08000000
APP_AGREEMENT_VER = 1  # bump to force re-read after text change

# theme (light minimal, same family as 班级·纪)
BG = "#f6f7f9"
CARD = "#ffffff"
LINE = "#e6e8eb"
FG = "#3d434b"
FG_SUB = "#8a8f98"
FG_DIM = "#aeb4bb"
GREEN = "#2e7d32"
GREEN_BG = "#e8f5e9"
GREEN_HOVER = "#d7ecd8"
BTN_BG = "#eef0f3"
BTN_HOVER = "#e2e5e9"
FONT = "Microsoft YaHei UI"

# processes / window classes owned by Mythware (老师端相关)
JY_PROC_NAMES = {
    "studentmain.exe", "dispcaphelper.exe", "masterhelper.exe", "prochelper.exe",
    "prochelper64.exe", "tdhelper.exe", "elcagent.exe", "mythware.exe", "dispfiltersvc.exe",
}
SKIP_CLASSES = {
    "progman", "shell_traywnd", "workerw", "shell_secondarytraywnd", "windows.ui.core.corewindow",
    "ime", "msctfime ui", "tasklistthumbnailwnd", "applicationframewindow",
}

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32 = ctypes.WinDLL("user32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)

LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t


def helper_path(name):
    p = os.path.join(APP_DIR, name)
    if os.path.exists(p):
        return p
    if not IS_FROZEN:
        p2 = os.path.join(APP_DIR, "build", name)
        if os.path.exists(p2):
            return p2
    return p


DEFAULT_CFG = {
    "agreed": False,
    "agreed_ver": 0,
    "hotkeys": {
        "hide_all": "ctrl+shift+a",
        "toggle_broadcast": "ctrl+shift+l",
        "open_recv": "ctrl+shift+f",
    },
    "recv_dir": "",
    "quick_popup": True,
    "quick_interval_min": 5,
    "auto_uninstall_at": "",
}


def load_cfg():
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    try:
        with open(CFG_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            if isinstance(d.get("hotkeys"), dict):
                cfg["hotkeys"].update({k: str(v) for k, v in d["hotkeys"].items() if k in cfg["hotkeys"]})
            if isinstance(d.get("recv_dir"), str):
                cfg["recv_dir"] = d["recv_dir"]
            cfg["quick_popup"] = bool(d.get("quick_popup", True))
            try:
                cfg["quick_interval_min"] = max(1, int(d.get("quick_interval_min", 5) or 5))
            except Exception:
                cfg["quick_interval_min"] = 5
            cfg["auto_uninstall_at"] = str(d.get("auto_uninstall_at", "") or "")
            cfg["agreed"] = bool(d.get("agreed", False))
            cfg["agreed_ver"] = int(d.get("agreed_ver", 0) or 0)
    except Exception:
        pass
    return cfg


def save_cfg(cfg):
    try:
        with open(CFG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ---------------- shared memory ----------------
class ShmStruct(ctypes.Structure):
    _fields_ = [
        ("magic", ctypes.c_uint32),
        ("armed", ctypes.c_long),
        ("flag_bcast", ctypes.c_long),
        ("flag_aux", ctypes.c_long),
        ("dll_status", ctypes.c_long),
    ]


class Shm:
    def __init__(self):
        k32.CreateFileMappingA.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.DWORD, ctypes.c_char_p]
        k32.CreateFileMappingA.restype = wt.HANDLE
        k32.MapViewOfFile.argtypes = [wt.HANDLE, wt.DWORD, wt.DWORD, wt.DWORD, ctypes.c_size_t]
        k32.MapViewOfFile.restype = ctypes.c_void_p
        self.h = k32.CreateFileMappingA(ctypes.c_void_p(-1).value, None, 0x04, 0, ctypes.sizeof(ShmStruct), SHM_NAME)
        self.p = k32.MapViewOfFile(self.h, 0xF001F, 0, 0, ctypes.sizeof(ShmStruct)) if self.h else None
        if self.p:
            self.s = ShmStruct.from_address(self.p)
            if self.s.magic != SHM_MAGIC:
                self.s.magic = SHM_MAGIC
                self.s.armed = 0
                self.s.flag_bcast = 0
                self.s.flag_aux = 0
                self.s.dll_status = 0
        else:
            self.s = None

    def set_bcast(self, on):
        if self.s:
            self.s.flag_bcast = 1 if on else 0

    def get_bcast(self):
        return bool(self.s.flag_bcast) if self.s else False

    def close(self):
        if self.p:
            k32.UnmapViewOfFile(ctypes.c_void_p(self.p))
            self.p = None
        if getattr(self, "h", None):
            k32.CloseHandle(self.h)
            self.h = None


# ---------------- process helpers ----------------
class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
        ("th32DefaultHeapID", ctypes.c_void_p), ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
        ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
        ("szExeFile", wt.WCHAR * 260),
    ]


k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
k32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.Process32NextW.argtypes = [wt.HANDLE, ctypes.c_void_p]


def find_pid(exe_name):
    snap = k32.CreateToolhelp32Snapshot(0x2, 0)
    if not snap or snap == ctypes.c_void_p(-1).value:
        return 0
    pe = PROCESSENTRY32W()
    pe.dwSize = ctypes.sizeof(pe)
    pid = 0
    try:
        ok = k32.Process32FirstW(snap, ctypes.byref(pe))
        while ok:
            if pe.szExeFile.lower() == exe_name.lower():
                pid = pe.th32ProcessID
                break
            ok = k32.Process32NextW(snap, ctypes.byref(pe))
    finally:
        k32.CloseHandle(snap)
    return pid


def process_path(pid):
    k32.OpenProcess.restype = wt.HANDLE
    k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        n = wt.DWORD(1024)
        k32.QueryFullProcessImageNameW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPWSTR, ctypes.POINTER(wt.DWORD)]
        if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
            return buf.value
    except Exception:
        pass
    finally:
        k32.CloseHandle(h)
    return ""


k32.TerminateProcess.argtypes = [wt.HANDLE, wt.UINT]
k32.TerminateProcess.restype = wt.BOOL


def kill_process(pid):
    h = k32.OpenProcess(0x0001, False, pid)  # PROCESS_TERMINATE
    if not h:
        h = k32.OpenProcess(0x0001 | 0x1000, False, pid)
    if not h:
        return False
    try:
        return bool(k32.TerminateProcess(h, 1))
    except Exception:
        return False
    finally:
        k32.CloseHandle(h)


def run_ctl(*args):
    ctl = helper_path("jyctl.exe")
    if not os.path.exists(ctl):
        return 1, "jyctl.exe missing"
    try:
        r = subprocess.run([ctl, "--exe", TARGET_EXE, *args], capture_output=True, timeout=15,
                           creationflags=CREATE_NO_WINDOW)
        out = (r.stdout or b"").decode("utf-8", "ignore") + (r.stderr or b"").decode("utf-8", "ignore")
        return r.returncode, out.strip()
    except Exception as e:
        return 1, str(e)


# ---------------- window enumeration (for teacher window guard) ----------------
ENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, LPARAM)
u32.EnumWindows.argtypes = [ENUMPROC, LPARAM]
u32.EnumWindows.restype = wt.BOOL
u32.IsWindow.argtypes = [wt.HWND]
u32.IsWindow.restype = wt.BOOL
u32.IsWindowVisible.argtypes = [wt.HWND]
u32.IsWindowVisible.restype = wt.BOOL
u32.IsIconic.argtypes = [wt.HWND]
u32.IsIconic.restype = wt.BOOL
u32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
u32.ShowWindow.restype = wt.BOOL
u32.ShowWindowAsync.argtypes = [wt.HWND, ctypes.c_int]
u32.ShowWindowAsync.restype = wt.BOOL
u32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
u32.GetWindowThreadProcessId.restype = wt.DWORD
u32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
u32.GetClassNameW.restype = ctypes.c_int
u32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
u32.GetWindowRect.restype = wt.BOOL
u32.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
u32.GetWindowLongW.restype = ctypes.c_long
u32.GetSystemMetrics.argtypes = [ctypes.c_int]
u32.GetSystemMetrics.restype = ctypes.c_int
u32.GetAsyncKeyState.argtypes = [ctypes.c_int]
u32.GetAsyncKeyState.restype = ctypes.c_short

SW_HIDE, SW_SHOW, SW_MINIMIZE, SW_RESTORE = 0, 5, 6, 9
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080


def enum_visible_windows():
    """visible top-level app windows: (hwnd, pid, class_lower)"""
    out = []

    def cb(h, lp):
        if not u32.IsWindowVisible(h):
            return True
        cls = ctypes.create_unicode_buffer(128)
        u32.GetClassNameW(h, cls, 128)
        c = cls.value.lower()
        if c in SKIP_CLASSES:
            return True
        if u32.GetWindowLongW(h, GWL_EXSTYLE) & WS_EX_TOOLWINDOW:
            return True
        pid = wt.DWORD(0)
        u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        out.append((h, pid.value, c))
        return True

    u32.EnumWindows(ENUMPROC(cb), 0)
    return out


def is_fullscreen_window(hwnd):
    r = wt.RECT()
    if not u32.GetWindowRect(hwnd, ctypes.byref(r)):
        return False
    w = r.right - r.left
    hh = r.bottom - r.top
    sw = u32.GetSystemMetrics(0)
    sh = u32.GetSystemMetrics(1)
    if sw <= 0 or sh <= 0:
        return False
    return w >= sw * 0.9 and hh >= sh * 0.9


# ---------------- hotkey parsing ----------------
MOD = {"alt": 1, "ctrl": 2, "control": 2, "shift": 4, "win": 8}
MOD_NOREPEAT = 0x4000
VK_EXTRA = {"space": 0x20, "tab": 0x09, "enter": 0x0D, "esc": 0x1B, "escape": 0x1B, "insert": 0x2D,
            "delete": 0x2E, "home": 0x24, "end": 0x23, "pgup": 0x21, "pgdn": 0x22}


def parse_hotkey(s):
    toks = [t.strip().lower() for t in str(s).split("+") if t.strip()]
    if not toks:
        raise ValueError("empty hotkey")
    key = toks[-1]
    mods = 0
    for t in toks[:-1]:
        if t not in MOD:
            raise ValueError("unknown modifier: " + t)
        mods |= MOD[t]
    if len(key) == 1:
        vk = ord(key.upper())
    elif key in VK_EXTRA:
        vk = VK_EXTRA[key]
    elif key.startswith("f") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12:
        vk = 0x70 + int(key[1:]) - 1
    else:
        raise ValueError("unknown key: " + key)
    return mods | MOD_NOREPEAT, vk


def _key_down(vk):
    return bool(u32.GetAsyncKeyState(vk) & 0x8000)


def combo_down(mods, vk):
    """exact modifier match for polling fallback"""
    need_alt = bool(mods & 1)
    need_ctrl = bool(mods & 2)
    need_shift = bool(mods & 4)
    need_win = bool(mods & 8)
    if _key_down(0x12) != need_alt:
        return False
    if _key_down(0x11) != need_ctrl:
        return False
    if _key_down(0x10) != need_shift:
        return False
    if (_key_down(0x5B) or _key_down(0x5C)) != need_win:
        return False
    return _key_down(vk)


# ---------------- hidden message window / tray / hotkeys ----------------
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, WPARAM, LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [
        ("style", wt.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HANDLE), ("hIcon", wt.HANDLE),
        ("hCursor", wt.HANDLE), ("hbrBackground", wt.HANDLE), ("lpszMenuName", wt.LPCWSTR),
        ("lpszClassName", wt.LPCWSTR),
    ]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.DWORD), ("hWnd", wt.HWND), ("uID", wt.UINT), ("uFlags", wt.UINT),
        ("uCallbackMessage", wt.UINT), ("hIcon", wt.HANDLE), ("szTip", wt.WCHAR * 128),
        ("dwState", wt.DWORD), ("dwStateMask", wt.DWORD), ("szInfo", wt.WCHAR * 256),
        ("uVersion", wt.UINT), ("szInfoTitle", wt.WCHAR * 64), ("dwInfoFlags", wt.DWORD),
        ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", wt.HANDLE),
    ]


class MSG(ctypes.Structure):
    _fields_ = [("hwnd", wt.HWND), ("message", wt.UINT), ("wParam", WPARAM), ("lParam", LPARAM),
                ("time", wt.DWORD), ("pt", wt.POINT)]


u32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, WPARAM, LPARAM]
u32.DefWindowProcW.restype = LRESULT
u32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU, wt.HANDLE, ctypes.c_void_p]
u32.CreateWindowExW.restype = wt.HWND
u32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
u32.GetMessageW.argtypes = [ctypes.POINTER(MSG), wt.HWND, wt.UINT, wt.UINT]
u32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
u32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
shell32.Shell_NotifyIconW.argtypes = [wt.DWORD, ctypes.c_void_p]
u32.RegisterHotKey.argtypes = [wt.HWND, ctypes.c_int, wt.UINT, wt.UINT]
u32.UnregisterHotKey.argtypes = [wt.HWND, ctypes.c_int]
u32.LoadIconW.argtypes = [wt.HANDLE, ctypes.c_void_p]
u32.LoadIconW.restype = wt.HANDLE
u32.CreatePopupMenu.restype = wt.HMENU
u32.AppendMenuW.argtypes = [wt.HMENU, wt.UINT, ctypes.c_size_t, wt.LPCWSTR]
u32.TrackPopupMenu.argtypes = [wt.HMENU, wt.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND, ctypes.c_void_p]
u32.TrackPopupMenu.restype = ctypes.c_int
u32.DestroyMenu.argtypes = [wt.HMENU]
u32.SetForegroundWindow.argtypes = [wt.HWND]
u32.SendMessageW.argtypes = [wt.HWND, wt.UINT, WPARAM, LPARAM]
u32.SendMessageW.restype = LRESULT
u32.GetCursorPos.argtypes = [ctypes.POINTER(wt.POINT)]
u32.PostMessageW.argtypes = [wt.HWND, wt.UINT, WPARAM, LPARAM]
k32.GetModuleHandleW.restype = wt.HANDLE

MENU_SHOW = 1
MENU_HIDE_ALL = 2
MENU_BCAST = 3
MENU_RECV = 4
MENU_SETTINGS = 5
MENU_UNINSTALL = 6
MENU_EXIT = 7
MENU_ABOUT = 8


class TrayHotkeyHost:
    """Dedicated thread owning a hidden window: tray icon + global hotkeys + menu."""

    def __init__(self, ui_queue, icon_ico=None):
        self.ui_queue = ui_queue
        self.hwnd = None
        self.ready = threading.Event()
        self.proc = WNDPROC(self._wndproc)  # keep ref
        self.hinst = k32.GetModuleHandleW(None)
        self.icon_ico = icon_ico
        t = threading.Thread(target=self._thread, daemon=True)
        t.start()
        self.ready.wait(5)

    def _load_icon(self):
        h = u32.LoadIconW(self.hinst, ctypes.c_void_p(1))
        if not h:
            h = u32.LoadIconW(None, ctypes.c_void_p(32512))
        return h

    def _thread(self):
        cls_name = "JyTkHiddenWnd_%d" % os.getpid()
        wc = WNDCLASSW()
        wc.lpfnWndProc = self.proc
        wc.hInstance = self.hinst
        wc.lpszClassName = cls_name
        u32.RegisterClassW(ctypes.byref(wc))
        self.hwnd = u32.CreateWindowExW(0, cls_name, "jytk", 0, 0, 0, 0, 0, None, None, self.hinst, None)
        icon = self._load_icon()
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = 0x1 | 0x2 | 0x4  # MESSAGE | ICON | TIP
        nid.uCallbackMessage = TRAY_MSG
        nid.hIcon = icon
        nid.szTip = "极域脱控 %s" % APP_VERSION
        self.nid = nid
        shell32.Shell_NotifyIconW(0, ctypes.byref(nid))
        self.icon = icon
        self.ready.set()
        msg = MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u32.TranslateMessage(ctypes.byref(msg))
            u32.DispatchMessageW(ctypes.byref(msg))

    def _menu(self):
        hmenu = u32.CreatePopupMenu()
        u32.AppendMenuW(hmenu, 0, MENU_SHOW, "显示窗口")
        u32.AppendMenuW(hmenu, 0, MENU_HIDE_ALL, "隐藏所有窗口 / 展示桌面")
        u32.AppendMenuW(hmenu, 0, MENU_BCAST, "打开 / 关闭老师投屏")
        u32.AppendMenuW(hmenu, 0, MENU_RECV, "获取老师下发文件")
        u32.AppendMenuW(hmenu, 0, MENU_SETTINGS, "设置快捷键…")
        u32.AppendMenuW(hmenu, 0x800, 0, None)  # separator
        u32.AppendMenuW(hmenu, 0, MENU_ABOUT, "关于 / 用户协议")
        u32.AppendMenuW(hmenu, 0, MENU_UNINSTALL, "一键卸载（清除痕迹）")
        u32.AppendMenuW(hmenu, 0, MENU_EXIT, "退出")
        return hmenu

    def _wndproc(self, hwnd, msg, wp, lp):
        if msg == TRAY_MSG:
            ev = lp & 0xFFFF
            if ev in (0x205, 0x7B):  # right up / context menu
                hmenu = self._menu()
                pt = wt.POINT()
                u32.GetCursorPos(ctypes.byref(pt))
                u32.SetForegroundWindow(hwnd)
                cmd = u32.TrackPopupMenu(hmenu, 0x100 | 0x0002 | 0x0040, pt.x, pt.y, 0, hwnd, None)
                u32.DestroyMenu(hmenu)
                if cmd:
                    self.ui_queue.put(("cmd", cmd))
            elif ev in (0x202, 0x203):  # left up / dblclk
                self.ui_queue.put(("cmd", MENU_SHOW))
            return 0
        if msg == WM_HOTKEY:
            self.ui_queue.put(("hotkey", int(wp)))
            return 0
        if msg == 0x8002:  # register pending hotkeys (must run in window's thread)
            res = {}
            for hid, (mods, vk) in (self._pending or {}).items():
                self._hk_result.pop(hid, None)
                ctypes.set_last_error(0)
                ok = bool(u32.RegisterHotKey(hwnd, hid, mods, vk))
                self._hk_result[hid] = ok
                res[hid] = ok
            self._pending = None
            self._hk_result.update(res)
            return 0
        if msg == 0x8003:  # unregister ids
            for hid in (self._pending_ids or []):
                u32.UnregisterHotKey(hwnd, hid)
            self._pending_ids = []
            return 0
        return u32.DefWindowProcW(hwnd, msg, wp, lp)

    _pending = None
    _pending_ids = []
    _hk_result = {}

    def register_hotkeys(self, hk_map):
        """hk_map: {id:int -> (mods,vk)}; returns dict id->bool (runs in window thread)"""
        self.unregister_hotkeys(list(hk_map.keys()))
        if not self.hwnd:
            return {k: False for k in hk_map}
        self._pending = dict(hk_map)
        u32.SendMessageW(self.hwnd, 0x8002, 0, 0)
        return {k: bool(self._hk_result.get(k, False)) for k in hk_map}

    def unregister_hotkeys(self, ids):
        if not self.hwnd:
            return
        self._pending_ids = list(ids)
        u32.SendMessageW(self.hwnd, 0x8003, 0, 0)

    def balloon_tip(self, title, text):
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = 0x10  # NIF_INFO
        nid.szInfoTitle = title
        nid.szInfo = text
        nid.dwInfoFlags = 0x1
        nid.uVersion = 4
        shell32.Shell_NotifyIconW(1, ctypes.byref(nid))

    def destroy(self):
        try:
            shell32.Shell_NotifyIconW(2, ctypes.byref(self.nid))
        except Exception:
            pass


# ---------------- recv files ----------------
def detect_recv_dir(cfg, pid=0):
    d = cfg.get("recv_dir", "")
    if d and os.path.isdir(d):
        return d
    cands = []
    if pid:
        p = process_path(pid)
        if p:
            inst = os.path.dirname(p)
            cands += [os.path.join(inst, x) for x in ("FileRecv", "Recv", "FileReceive", "Receive")]
    home = os.path.expanduser("~")
    cands += [
        os.path.join(home, "Documents", "Mythware"),
        os.path.join(home, "Documents", "极域"),
        os.path.join(home, "Documents", "Mythware", "FileRecv"),
        os.path.join(home, "Desktop", "FileRecv"),
    ]
    for c in cands:
        if c and os.path.isdir(c):
            return c
    return ""


def list_recent_files(folder, limit=8):
    out = []
    if not folder or not os.path.isdir(folder):
        return out
    try:
        for root, dirs, files in os.walk(folder):
            depth = root[len(folder):].count(os.sep)
            if depth > 2:
                dirs[:] = []
                continue
            for fn in files:
                fp = os.path.join(root, fn)
                try:
                    st = os.stat(fp)
                    out.append((st.st_mtime, fp))
                except OSError:
                    pass
    except Exception:
        pass
    out.sort(reverse=True)
    return [x[1] for x in out[:limit]]


# ---------------- agreement dialog ----------------
def _center_top(top, parent, w, h):
    top.update_idletasks()
    try:
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        if pw <= 1 or ph <= 1:
            raise ValueError
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
    except Exception:
        sw = top.winfo_screenwidth()
        sh = top.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
    top.geometry("%dx%d+%d+%d" % (w, h, max(0, x), max(0, y)))


def _flat_btn(parent, text, cmd, primary=False, width=9):
    f = (FONT, 9)
    b = tk.Button(parent, text=text, command=cmd,
                  bg=GREEN_BG if primary else BTN_BG,
                  fg=GREEN if primary else FG,
                  activebackground=GREEN_HOVER if primary else BTN_HOVER,
                  activeforeground=GREEN if primary else FG,
                  relief="flat", bd=0, font=f, width=width,
                  cursor="hand2", highlightthickness=0)

    def on_enter(_e):
        if str(b.cget("state")) != "disabled":
            b.configure(bg=GREEN_HOVER if primary else BTN_HOVER)

    def on_leave(_e):
        if str(b.cget("state")) != "disabled":
            b.configure(bg=GREEN_BG if primary else BTN_BG)

    b.bind("<Enter>", on_enter)
    b.bind("<Leave>", on_leave)
    return b


def agreement_dialog(root, ask=True):
    """First-run agreement: must scroll to the end before '同意' unlocks.
    ask=False -> read-only about dialog."""
    res = {"ok": False}
    top = tk.Toplevel(root)
    top.title(AGREEMENT_TITLE if ask else "关于")
    top.configure(bg=BG)
    top.resizable(False, False)
    try:
        if root.winfo_viewable():
            top.transient(root)
    except Exception:
        pass
    W, H = 560, 560
    _center_top(top, root, W, H)

    f = (FONT, 9)
    head = tk.Frame(top, bg=CARD, highlightthickness=1, highlightbackground=LINE)
    head.pack(fill="x", padx=20, pady=(18, 0))
    tk.Label(head, text="极域脱控器", bg=CARD, fg=FG, font=(FONT, 12, "bold")).pack(pady=(12, 2))
    tk.Label(head, text="%s · 作者 %s" % (APP_VERSION, AUTHOR), bg=CARD, fg=FG_SUB,
             font=(FONT, 8)).pack(pady=(0, 10))

    body = tk.Frame(top, bg=CARD, highlightthickness=1, highlightbackground=LINE)
    body.pack(fill="both", expand=True, padx=20, pady=(8, 0))
    txt = tk.Text(body, wrap="word", font=f, bg=CARD, fg=FG, bd=0, highlightthickness=0,
                  padx=16, pady=10, spacing1=1, spacing3=5, cursor="arrow", height=14)
    sb = tk.Scrollbar(body, orient="vertical", command=txt.yview)
    txt.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y", pady=8, padx=(0, 6))
    txt.pack(side="left", fill="both", expand=True)

    txt.tag_configure("title", font=(FONT, 11, "bold"), foreground=FG, spacing3=8)
    txt.tag_configure("h", font=(FONT, 10, "bold"), foreground=GREEN, spacing1=8, spacing3=4)
    txt.tag_configure("p", font=f, foreground=FG)
    txt.tag_configure("sign", font=f, foreground=FG_SUB, spacing1=6)

    for line in AGREEMENT_TEXT.splitlines():
        s = line.strip()
        if not s:
            txt.insert("end", "\n")
            continue
        if s.startswith("极域脱控器 用户协议"):
            txt.insert("end", s + "\n", "title")
        elif len(s) > 1 and s[0] in "一二三四五六" and "、" in s[:3]:
            txt.insert("end", s + "\n", "h")
        elif s.startswith("作者："):
            txt.insert("end", s + "\n", "sign")
        else:
            txt.insert("end", s + "\n", "p")

    # read-only, but allow navigation keys
    NAV_KEYS = {"Up", "Down", "Left", "Right", "Prior", "Next", "Home", "End"}

    def on_key(e):
        return None if e.keysym in NAV_KEYS else "break"

    txt.bind("<Key>", on_key)
    txt.focus_set()

    footer = tk.Frame(top, bg=BG)
    footer.pack(side="bottom", fill="x", padx=20, pady=(6, 12))
    hint_var = tk.StringVar(value="")
    hint_lbl = tk.Label(footer, textvariable=hint_var, bg=BG, fg=FG_SUB, font=(FONT, 8), anchor="w")
    hint_lbl.pack(side="top", anchor="w", pady=(0, 6))
    bf = tk.Frame(footer, bg=BG)
    bf.pack(fill="x")

    def on_agree():
        res["ok"] = True
        top.destroy()

    def on_reject():
        res["ok"] = False
        top.destroy()

    if ask:
        b_ok = _flat_btn(bf, "同意", on_agree, True)
        b_ok.configure(state="disabled", bg=BTN_BG, fg=FG_DIM, text="同意（请先读完）",
                       disabledforeground=FG_DIM)
        b_ok.pack(side="right")
        b_no = _flat_btn(bf, "不同意", on_reject, False)
        b_no.pack(side="left")
        top.protocol("WM_DELETE_WINDOW", on_reject)

        def check_read():
            if not top.winfo_exists():
                return
            try:
                _, last = txt.yview()
            except Exception:
                return
            if last >= 0.99:
                try:
                    b_ok.configure(state="normal", text="同意", bg=GREEN_BG, fg=GREEN, cursor="hand2")
                    hint_var.set("已阅读至末尾，可以同意。")
                except Exception:
                    return
            else:
                hint_var.set("请滚动阅读至文末（已读 %d%%），读完后才能同意。" % min(99, int(last * 100)))
                top.after(180, check_read)

        top.after(180, check_read)
    else:
        b_close = _flat_btn(bf, "关闭", on_agree, True)
        b_close.pack(side="right")
        top.protocol("WM_DELETE_WINDOW", on_agree)
        hint_var.set("滚轮或拖动滚动条查看全文。")

    top.grab_set()
    top.focus_set()
    root.wait_window(top)
    return res["ok"]


# ---------------- main app ----------------
class App:
    def __init__(self):
        self.cfg = load_cfg()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("极域脱控")
        self.root.configure(bg=BG)

        # first-run agreement (must read to the end before agreeing)
        if not (self.cfg.get("agreed", False) and int(self.cfg.get("agreed_ver", 0)) >= APP_AGREEMENT_VER):
            if not agreement_dialog(self.root, ask=True):
                self.root.destroy()
                os._exit(0)
            self.cfg["agreed"] = True
            self.cfg["agreed_ver"] = APP_AGREEMENT_VER
            save_cfg(self.cfg)

        W, H = 380, 296
        self.root.geometry("%dx%d" % (W, H))
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self._center(W, H)

        self.shm = Shm()
        self.shm.set_bcast(False)
        self.q = queue.Queue()
        self.pid = 0
        self.connected = False
        self.armed_pid = 0
        self.stop_ev = threading.Event()
        self.recv_dir = ""
        self._file_list = []
        self._minimized = []  # hwnds minimized by the teacher-window guard
        self._quick_dialog = None
        self._last_popup = time.time()
        self.hk_ids = {"hide_all": 101, "toggle_broadcast": 102, "open_recv": 103}
        self.hk_status = {}
        self.tray = TrayHotkeyHost(self.q)
        self._apply_hotkeys()

        # ---- header: status dot + status text ----
        head = tk.Frame(self.root, bg=BG)
        head.pack(fill="x", padx=22, pady=(20, 0))
        self.dot = tk.Canvas(head, width=10, height=10, bg=BG, highlightthickness=0)
        self.dot_id = self.dot.create_oval(1, 1, 9, 9, fill="#c9ced4", outline="")
        self.dot.pack(side="left", padx=(0, 8), pady=(7, 0))
        self.status_var = tk.StringVar(value="未发现极域进程，等待连接")
        self.status = tk.Label(head, textvariable=self.status_var, bg=BG, fg=FG_SUB,
                               font=(FONT, 12), wraplength=300, justify="left", anchor="w")
        self.status.pack(side="left", fill="x", expand=True)

        tk.Label(self.root, text="%s · %s" % (APP_VERSION, AUTHOR), bg=BG, fg=FG_DIM,
                 font=(FONT, 8), anchor="w").pack(fill="x", padx=24, pady=(2, 0))

        self.hint_var = tk.StringVar(value="")
        self.hint = tk.Label(self.root, textvariable=self.hint_var, bg=BG, fg=FG_SUB,
                             font=(FONT, 8), anchor="w")
        self.hint.pack(fill="x", padx=24, pady=(8, 0))

        # ---- recv files card (no top buttons) ----
        card = tk.Frame(self.root, bg=CARD, highlightthickness=1, highlightbackground=LINE)
        card.pack(fill="both", expand=True, padx=22, pady=(12, 0))
        tk.Label(card, text="老师下发文件", bg=CARD, fg=FG_DIM, font=(FONT, 8),
                 anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        self.files = tk.Listbox(card, height=4, bd=0, highlightthickness=0, bg=CARD, fg=FG,
                                font=(FONT, 9), relief="flat", activestyle="none",
                                selectbackground=GREEN_BG, selectforeground=GREEN)
        self.files.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.files.bind("<Double-Button-1>", self._open_selected_file)

        # ---- bottom buttons only ----
        bf = tk.Frame(self.root, bg=BG)
        bf.pack(side="bottom", fill="x", padx=22, pady=12)

        def mk(text, cmd, width=10):
            b = tk.Button(bf, text=text, command=cmd, bg=BTN_BG, fg=FG,
                          activebackground=BTN_HOVER, activeforeground=FG,
                          relief="flat", bd=0, font=(FONT, 9), width=width,
                          cursor="hand2", highlightthickness=0)
            b.bind("<Enter>", lambda e: b.configure(bg=BTN_HOVER))
            b.bind("<Leave>", lambda e: b.configure(bg=BTN_BG))
            return b

        self.btn_about = mk("关于", self.show_about, width=8)
        self.btn_about.pack(side="left")
        self.btn_hide = mk("隐藏", self.hide_to_tray)
        self.btn_hide.pack(side="left", padx=(10, 0))
        self.btn_settings = mk("设置", self.open_settings, width=8)
        self.btn_settings.pack(side="left", padx=(10, 0))
        self.btn_exit = mk("退出", self.exit_app)
        self.btn_exit.pack(side="right")

        self.root.deiconify()
        self._update_hint()
        threading.Thread(target=self._watch_proc, daemon=True).start()
        threading.Thread(target=self._guard_thread, daemon=True).start()
        threading.Thread(target=self._hotkey_fallback_thread, daemon=True).start()
        threading.Thread(target=self._timer_thread, daemon=True).start()
        self.root.after(100, self._poll)
        self.root.after(1500, self._refresh_files)

    def _center(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry("%dx%d+%d+%d" % (w, h, (sw - w) // 2, (sh - h) // 3))

    def _apply_hotkeys(self):
        hk_map = {}
        self.hk_status = {}
        for name, hid in self.hk_ids.items():
            s = self.cfg["hotkeys"].get(name, "")
            try:
                mods, vk = parse_hotkey(s)
                hk_map[hid] = (mods, vk)
            except Exception:
                self.hk_status[name] = False
        res = self.tray.register_hotkeys(hk_map)
        for name, hid in self.hk_ids.items():
            if hid in hk_map:
                self.hk_status[name] = res.get(hid, False)

    def _hotkey_fallback_thread(self):
        """polling fallback for keys that failed RegisterHotKey (ensures hotkeys always work)"""
        last = {k: False for k in self.hk_ids}
        while not self.stop_ev.is_set():
            try:
                for name, hid in self.hk_ids.items():
                    if self.hk_status.get(name, True):
                        last[name] = False
                        continue
                    try:
                        mods, vk = parse_hotkey(self.cfg["hotkeys"].get(name, ""))
                        mods &= ~MOD_NOREPEAT
                    except Exception:
                        continue
                    down = combo_down(mods, vk)
                    if down and not last[name]:
                        self.q.put(("hotkey", hid))
                    last[name] = down
            except Exception:
                pass
            time.sleep(0.04)

    def _update_hint(self):
        hk = self.cfg["hotkeys"]
        state = "开" if self.shm.get_bcast() else "关"
        self.hint_var.set("%s 隐藏 · %s 投屏（%s）· %s 收文件" % (
            hk.get("hide_all", ""), hk.get("toggle_broadcast", ""), state, hk.get("open_recv", "")))

    # ------- teacher window guard -------
    def _guard_thread(self):
        while not self.stop_ev.is_set():
            try:
                self._guard_tick()
            except Exception:
                pass
            time.sleep(0.35)

    def _guard_tick(self):
        pid0 = self.armed_pid
        if not pid0:
            return
        # 打开投屏（flag_bcast=1）：恢复此前被隐藏/最小化的极域窗口，并暂停干预
        if self.shm.get_bcast():
            for h in self._minimized:
                try:
                    if u32.IsWindow(h):
                        if u32.IsIconic(h):
                            u32.ShowWindow(h, SW_RESTORE)
                        elif not u32.IsWindowVisible(h):
                            u32.ShowWindow(h, SW_SHOW)
                except Exception:
                    pass
            self._minimized = []
            return
        # 关闭投屏（默认）：极域进程的任何可见窗口→最小化（不结束进程，保证可再次打开）
        p0 = process_path(pid0)
        base_dir = os.path.dirname(p0).lower() if p0 else ""
        selfpid = os.getpid()
        for h, pid, cls in enum_visible_windows():
            if pid == selfpid:
                continue
            if pid != pid0:
                p = process_path(pid)
                if not p:
                    continue
                name = os.path.basename(p).lower()
                is_jy = name in JY_PROC_NAMES or (base_dir and p.lower().startswith(base_dir + os.sep))
                if not is_jy:
                    continue
            if not u32.IsWindow(h) or u32.IsIconic(h):
                continue
            u32.ShowWindow(h, SW_MINIMIZE)
            if h not in self._minimized:
                self._minimized.append(h)

    # ------- timed quick-uninstall popup & scheduled uninstall -------
    def _timer_thread(self):
        while not self.stop_ev.is_set():
            try:
                if self.cfg.get("quick_popup", True):
                    interval = max(1, int(self.cfg.get("quick_interval_min", 5) or 5)) * 60
                    if time.time() - self._last_popup >= interval:
                        self._last_popup = time.time()
                        self.q.put(("quick_popup", None))
                au = str(self.cfg.get("auto_uninstall_at", "") or "").strip()
                if au:
                    try:
                        t = time.strptime(au, "%Y-%m-%d %H:%M")
                        if time.time() >= time.mktime(t):
                            self.cfg["auto_uninstall_at"] = ""
                            save_cfg(self.cfg)
                            self.q.put(("auto_uninstall", None))
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(1)

    def _quick_popup_dialog(self):
        if self._quick_dialog is not None and tk.Toplevel.winfo_exists(self._quick_dialog):
            try:
                self._quick_dialog.lift()
                self._quick_dialog.focus_force()
            except Exception:
                pass
            return
        top = tk.Toplevel(self.root)
        top.title("极域脱控")
        top.configure(bg=CARD)
        top.resizable(False, False)
        top.attributes("-topmost", True)
        self._quick_dialog = top
        W, H = 320, 172
        _center_top(top, self.root, W, H)
        tk.Label(top, text="是否快速卸载？", bg=CARD, fg=FG, font=(FONT, 12, "bold"), anchor="w").pack(fill="x", padx=22, pady=(20, 6))
        tk.Label(top, text="将解除注入、恢复极域受控，并删除程序全部文件。", bg=CARD, fg=FG_SUB,
                 font=(FONT, 9), anchor="w", justify="left", wraplength=270).pack(fill="x", padx=22)
        bf = tk.Frame(top, bg=CARD)
        bf.pack(side="bottom", fill="x", padx=22, pady=(10, 18))
        def do_quick():
            try:
                top.destroy()
            except Exception:
                pass
            self._quick_dialog = None
            self.uninstall(confirm=False)
        def do_later():
            try:
                top.destroy()
            except Exception:
                pass
            self._quick_dialog = None
        b_yes = tk.Button(bf, text="快速卸载", command=do_quick, bg=GREEN_BG, fg=GREEN, activebackground=GREEN_HOVER,
                          activeforeground=GREEN, relief="flat", bd=0, font=(FONT, 9, "bold"), width=10, cursor="hand2")
        b_yes.pack(side="right")
        b_no = tk.Button(bf, text="暂不", command=do_later, bg=BTN_BG, fg=FG, activebackground=BTN_HOVER,
                         activeforeground=FG, relief="flat", bd=0, font=(FONT, 9), width=10, cursor="hand2")
        b_no.pack(side="right", padx=(0, 10))
        top.protocol("WM_DELETE_WINDOW", do_later)

    # ------- actions -------
    def show_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_about(self):
        self.show_window()
        agreement_dialog(self.root, ask=False)

    def hide_all_desktop(self):
        self.root.withdraw()
        VK_LWIN, VK_D = 0x5B, 0x44
        KEYUP = 0x2
        u32.keybd_event(VK_LWIN, 0, 0, 0)
        u32.keybd_event(VK_D, 0, 0, 0)
        u32.keybd_event(VK_D, 0, KEYUP, 0)
        u32.keybd_event(VK_LWIN, 0, KEYUP, 0)

    def toggle_broadcast(self):
        newv = not self.shm.get_bcast()
        self.shm.set_bcast(newv)
        self._update_hint()

    def open_recv(self):
        d = self.recv_dir or detect_recv_dir(self.cfg, self.pid)
        if d and os.path.isdir(d):
            self.recv_dir = d
            try:
                os.startfile(d)
            except Exception:
                pass
        else:
            messagebox.showinfo("极域脱控", "未找到老师下发文件的接收目录。\n请右键托盘图标 → 设置快捷键/接收目录，手动指定。", parent=self.root)
            self.open_settings()

    def _open_selected_file(self, _ev=None):
        sel = self.files.curselection()
        if not sel:
            return
        i = sel[0]
        if i < len(self._file_list):
            fp = self._file_list[i]
            try:
                os.startfile(fp)
            except Exception:
                pass

    def open_settings(self):
        top = tk.Toplevel(self.root)
        top.title("设置")
        top.configure(bg=BG)
        top.resizable(False, False)
        top.transient(self.root)
        _center_top(top, self.root, 420, 430)
        top.grab_set()
        f = (FONT, 9)
        rows = [("hide_all", "隐藏所有窗口"), ("toggle_broadcast", "开关老师投屏"), ("open_recv", "获取下发文件")]
        vars_ = {}
        r = 0
        tk.Label(top, text="快捷键", bg=BG, fg=FG_DIM, font=(FONT, 8), anchor="w").grid(row=r, column=0, columnspan=2, sticky="w", padx=18, pady=(12, 2)); r += 1
        for key, label in rows:
            tk.Label(top, text=label, bg=BG, fg=FG, font=f).grid(row=r, column=0, sticky="w", padx=(18, 8), pady=6)
            v = tk.StringVar(value=self.cfg["hotkeys"].get(key, ""))
            tk.Entry(top, textvariable=v, font=f, width=22, relief="flat", highlightthickness=1,
                     highlightbackground="#dfe3e8", bg=CARD, fg=FG).grid(row=r, column=1, padx=(0, 18), pady=6)
            vars_[key] = v
            r += 1
        tk.Label(top, text="接收目录", bg=BG, fg=FG, font=f).grid(row=r, column=0, sticky="w", padx=(18, 8), pady=6)
        dv = tk.StringVar(value=self.cfg.get("recv_dir", ""))
        tk.Entry(top, textvariable=dv, font=f, width=22, relief="flat", highlightthickness=1,
                 highlightbackground="#dfe3e8", bg=CARD, fg=FG).grid(row=r, column=1, padx=(0, 18), pady=6, sticky="w")

        def browse():
            d = filedialog.askdirectory(parent=top)
            if d:
                dv.set(d)
        tk.Button(top, text="浏览", command=browse, bg=BTN_BG, fg=FG, relief="flat", bd=0,
                  font=f, cursor="hand2").grid(row=r, column=1, sticky="e", padx=(0, 18), pady=6)
        r += 1

        # quick-uninstall popup settings
        tk.Label(top, text="快速卸载提醒", bg=BG, fg=FG_DIM, font=(FONT, 8), anchor="w").grid(row=r, column=0, columnspan=2, sticky="w", padx=18, pady=(14, 2)); r += 1
        qp_var = tk.BooleanVar(value=bool(self.cfg.get("quick_popup", True)))
        tk.Checkbutton(top, text="定时弹出“是否快速卸载？”", variable=qp_var, bg=BG, fg=FG, font=f,
                       activebackground=BG, activeforeground=FG, selectcolor=CARD, highlightthickness=0,
                       cursor="hand2").grid(row=r, column=0, columnspan=2, sticky="w", padx=(16, 8), pady=6); r += 1
        rowf = tk.Frame(top, bg=BG)
        rowf.grid(row=r, column=0, columnspan=2, sticky="w", padx=(18, 8), pady=6)
        tk.Label(rowf, text="弹出间隔", bg=BG, fg=FG, font=f).pack(side="left")
        iv_var = tk.StringVar(value=str(int(self.cfg.get("quick_interval_min", 5) or 5)))
        tk.Entry(rowf, textvariable=iv_var, font=f, width=6, relief="flat", highlightthickness=1,
                 highlightbackground="#dfe3e8", bg=CARD, fg=FG).pack(side="left", padx=(8, 6))
        tk.Label(rowf, text="分钟", bg=BG, fg=FG_SUB, font=f).pack(side="left")
        r += 1
        af_var = tk.BooleanVar(value=bool(self.cfg.get("auto_uninstall_at", "")))
        tk.Checkbutton(top, text="定时卸载（到点静默执行快速卸载）", variable=af_var, bg=BG, fg=FG, font=f,
                       activebackground=BG, activeforeground=FG, selectcolor=CARD, highlightthickness=0,
                       cursor="hand2").grid(row=r, column=0, columnspan=2, sticky="w", padx=(16, 8), pady=6); r += 1
        rowt = tk.Frame(top, bg=BG)
        rowt.grid(row=r, column=0, columnspan=2, sticky="w", padx=(18, 8), pady=6)
        tk.Label(rowt, text="卸载时间", bg=BG, fg=FG, font=f).pack(side="left")
        at_var = tk.StringVar(value=self.cfg.get("auto_uninstall_at", "") or time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + 3600)))
        tk.Entry(rowt, textvariable=at_var, font=f, width=17, relief="flat", highlightthickness=1,
                 highlightbackground="#dfe3e8", bg=CARD, fg=FG).pack(side="left", padx=(8, 6))
        tk.Label(rowt, text="格式 2026-12-24 18:00", bg=BG, fg=FG_DIM, font=(FONT, 8)).pack(side="left")
        r += 1

        def save():
            new_hk = {k: vars_[k].get().strip().lower() for k in vars_}
            for k, s in new_hk.items():
                try:
                    parse_hotkey(s)
                except Exception:
                    messagebox.showerror("设置", "快捷键格式错误：%s\n示例：ctrl+shift+a" % s, parent=top)
                    return
            try:
                iv = int(iv_var.get().strip())
                if iv < 1 or iv > 1440:
                    raise ValueError
            except Exception:
                messagebox.showerror("设置", "弹出间隔需为 1–1440 的整数分钟", parent=top)
                return
            au = ""
            if af_var.get():
                at = at_var.get().strip()
                try:
                    time.strptime(at, "%Y-%m-%d %H:%M")
                except Exception:
                    messagebox.showerror("设置", "定时卸载时间格式错误\n请使用：2026-12-24 18:00", parent=top)
                    return
                au = at
            self.cfg["hotkeys"] = new_hk
            self.cfg["recv_dir"] = dv.get().strip()
            self.cfg["quick_popup"] = bool(qp_var.get())
            self.cfg["quick_interval_min"] = iv
            self.cfg["auto_uninstall_at"] = au
            self._apply_hotkeys()
            bad = [k for k, ok in self.hk_status.items() if not ok]
            if bad:
                messagebox.showwarning("设置", "以下快捷键注册失败（可能被占用），已改用按键轮询兜底：%s" % ", ".join(bad), parent=top)
            save_cfg(self.cfg)
            self.recv_dir = ""
            self._refresh_files()
            self._update_hint()
            top.destroy()

        bf = tk.Frame(top, bg=BG)
        bf.grid(row=r, column=0, columnspan=2, pady=12)
        tk.Button(bf, text="保存", command=save, bg=GREEN_BG, fg=GREEN, relief="flat", bd=0,
                  font=f, width=9, cursor="hand2").pack(side="left", padx=6)
        tk.Button(bf, text="取消", command=top.destroy, bg=BTN_BG, fg=FG, relief="flat", bd=0,
                  font=f, width=9, cursor="hand2").pack(side="left", padx=6)

    def uninstall(self, confirm=True):
        if confirm and not messagebox.askyesno("一键卸载", "将解除注入、恢复极域受控，并删除本程序全部文件。\n确定继续？", parent=self.root):
            return
        self.stop_ev.set()
        run_ctl("uninstall")
        try:
            self.tray.destroy()
        except Exception:
            pass
        self.shm.close()
        exe = sys.executable if IS_FROZEN else os.path.join(APP_DIR, "build", "极域脱控器.exe")
        targets = [exe, helper_path("jyctl.exe"), helper_path("jyhook.dll"), CFG_PATH]
        bat = os.path.join(os.environ.get("TEMP", APP_DIR), "jy_uninst_%d.cmd" % os.getpid())
        lines = ["@echo off", "timeout /t 2 /nobreak >nul"]
        for t in targets:
            lines.append('del /f /q "%s" >nul 2>nul' % t)
        lines.append('del /f /q "%~f0" >nul 2>nul')
        try:
            with open(bat, "w", encoding="mbcs", errors="ignore") as f:
                f.write("\r\n".join(lines) + "\r\n")
            subprocess.Popen(["cmd", "/c", bat], creationflags=CREATE_NO_WINDOW | 0x00000008)
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    def exit_app(self):
        self.stop_ev.set()
        run_ctl("uninstall")
        try:
            self.tray.destroy()
        except Exception:
            pass
        try:
            self.shm.close()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    # ------- background -------
    def _watch_proc(self):
        fail = 0
        while not self.stop_ev.is_set():
            pid = find_pid(TARGET_EXE)
            if not pid:
                self.armed_pid = 0
                fail = 0
                self.q.put(("state", (False, 0, "未发现极域进程，等待连接")))
            else:
                if self.armed_pid != pid:
                    rc, out = run_ctl("arm")
                    if rc == 0 and ("armed" in out):
                        self.armed_pid = pid
                        fail = 0
                    else:
                        fail += 1
                        self.q.put(("state", (False, pid, "发现极域，正在注入…" if fail < 3 else "注入失败，重试中…")))
                        time.sleep(1.0)
                        continue
                self.shm.set_bcast(self.shm.get_bcast())
                self.q.put(("state", (True, pid, "已连接 · 脱控中")))
            time.sleep(1.0)

    def _poll(self):
        try:
            while True:
                typ, data = self.q.get_nowait()
                if typ == "state":
                    connected, pid, text = data
                    self.connected = connected
                    self.pid = pid
                    self.status_var.set(text)
                    self.status.configure(fg=GREEN if connected else FG_SUB)
                    self.dot.itemconfigure(self.dot_id, fill=GREEN if connected else "#c9ced4")
                elif typ == "hotkey":
                    hid = data
                    if hid == self.hk_ids["hide_all"]:
                        self.hide_all_desktop()
                    elif hid == self.hk_ids["toggle_broadcast"]:
                        self.toggle_broadcast()
                    elif hid == self.hk_ids["open_recv"]:
                        self.open_recv()
                elif typ == "quick_popup":
                    self._quick_popup_dialog()
                elif typ == "auto_uninstall":
                    self.uninstall(confirm=False)
                elif typ == "cmd":
                    c = data
                    if c == MENU_SHOW:
                        self.show_window()
                    elif c == MENU_HIDE_ALL:
                        self.hide_all_desktop()
                    elif c == MENU_BCAST:
                        self.toggle_broadcast()
                    elif c == MENU_RECV:
                        self.open_recv()
                    elif c == MENU_SETTINGS:
                        self.show_window()
                        self.open_settings()
                    elif c == MENU_ABOUT:
                        self.show_about()
                    elif c == MENU_UNINSTALL:
                        self.uninstall()
                    elif c == MENU_EXIT:
                        self.exit_app()
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def _refresh_files(self):
        try:
            d = self.recv_dir or detect_recv_dir(self.cfg, self.pid)
            self.recv_dir = d
            self._file_list = list_recent_files(d, 8)
            self.files.delete(0, "end")
            if self._file_list:
                for fp in self._file_list:
                    self.files.insert("end", "  " + os.path.basename(fp))
            else:
                self.files.insert("end", "  暂无文件")
        except Exception:
            pass
        self.root.after(2000, self._refresh_files)

    def run(self):
        self.root.mainloop()


def selftest():
    ok = True
    try:
        assert parse_hotkey("ctrl+shift+a") == (0x4000 | 2 | 4, ord("A"))
        assert parse_hotkey("ctrl+alt+f5") == (0x4000 | 2 | 1, 0x74)
    except Exception as e:
        print("hotkey fail", e)
        ok = False
    n_chars = len([c for c in AGREEMENT_TEXT if "\u4e00" <= c <= "\u9fff"])
    print("agreement chars:", n_chars)
    if n_chars < 1800 or "技术参考" not in AGREEMENT_TEXT or "不会损坏电脑" not in AGREEMENT_TEXT or "不承担责任" not in AGREEMENT_TEXT:
        print("agreement text fail")
        ok = False
    if "snapshot" not in APP_VERSION or AUTHOR != "czy-cmd":
        print("version/author fail")
        ok = False
    s = Shm()
    if s.s is None:
        print("shm fail")
        ok = False
    else:
        s.close()
    if find_pid("__no_such_proc__.exe") != 0:
        print("proc enum fail")
        ok = False
    print("SELFTEST", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    App().run()
