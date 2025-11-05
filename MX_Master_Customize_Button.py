# mx_hook_remap.py
# Windows-only low-level mouse hook (WH_MOUSE_LL) that swallows XButtons and remaps:
#   XButton1 → PageUp
#   XButton2 → PageDown
#   Middle   → Ctrl + PageUp
# Press ESC to exit.
# Notes:
# - Requires 64-bit Python on 64-bit Windows for best compatibility.
# - If hook install fails with Access Denied, corp policy may block global hooks.

import ctypes
import threading
from ctypes import wintypes

# ---- Fix for Python builds missing ULONG_PTR ----
if not hasattr(wintypes, "ULONG_PTR"):
    if ctypes.sizeof(ctypes.c_void_p) == ctypes.sizeof(ctypes.c_uint64):
        wintypes.ULONG_PTR = ctypes.c_uint64
    else:
        wintypes.ULONG_PTR = ctypes.c_uint32

# ---- WinAPI typedefs / prototypes ----
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

HHOOK     = wintypes.HANDLE
HINSTANCE = wintypes.HINSTANCE
DWORD     = wintypes.DWORD
WPARAM    = wintypes.WPARAM
LPARAM    = wintypes.LPARAM
LRESULT   = wintypes.LPARAM   # sufficient for 64-bit callback

# Low-level mouse proc signature: LRESULT CALLBACK(int nCode, WPARAM wParam, LPARAM lParam)
LowLevelMouseProc = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, WPARAM, LPARAM)

# Set explicit arg/return types (critical)
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, LowLevelMouseProc, HINSTANCE, DWORD]
user32.SetWindowsHookExW.restype  = HHOOK

user32.CallNextHookEx.argtypes = [HHOOK, ctypes.c_int, WPARAM, LPARAM]
user32.CallNextHookEx.restype  = LRESULT

user32.UnhookWindowsHookEx.argtypes = [HHOOK]
user32.UnhookWindowsHookEx.restype  = wintypes.BOOL

user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, ctypes.c_uint, ctypes.c_uint]
user32.GetMessageW.restype  = ctypes.c_int

user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]

kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype  = HINSTANCE

# ---- Constants ----
WH_MOUSE_LL     = 14
WM_XBUTTONDOWN  = 0x020B
WM_XBUTTONUP    = 0x020C
WM_MBUTTONDOWN  = 0x0207
WM_MBUTTONUP    = 0x0208

VK_CONTROL = 0x11
VK_PRIOR   = 0x21  # Page Up
VK_NEXT    = 0x22  # Page Down
VK_ESCAPE  = 0x1B

XBUTTON1 = 0x0001
XBUTTON2 = 0x0002

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002

# ---- Structures ----
class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("pt",         wintypes.POINT),
        ("mouseData",  DWORD),
        ("flags",      DWORD),
        ("time",       DWORD),
        ("dwExtraInfo", wintypes.ULONG_PTR),
    ]

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk",        wintypes.WORD),
        ("wScan",      wintypes.WORD),
        ("dwFlags",    DWORD),
        ("time",       DWORD),
        ("dwExtraInfo", wintypes.ULONG_PTR),
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("iu",   INPUT_UNION),
    ]

# ---- SendInput helpers ----
def _send_vk(vk, down=True):
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.iu.ki = KEYBDINPUT(wVk=vk, wScan=0, dwFlags=(0 if down else KEYEVENTF_KEYUP), time=0, dwExtraInfo=0)
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def send_pgup():
    _send_vk(VK_PRIOR, True); _send_vk(VK_PRIOR, False)

def send_pgdn():
    _send_vk(VK_NEXT, True);  _send_vk(VK_NEXT, False)

def send_ctrl_pgup():
    _send_vk(VK_CONTROL, True)
    send_pgup()
    _send_vk(VK_CONTROL, False)

# (Unused in mapping but handy if you want it later)
def send_ctrl_pgdn():
    _send_vk(VK_CONTROL, True)
    send_pgdn()
    _send_vk(VK_CONTROL, False)

# ---- Hook state & utilities ----
hook_handle = None
running = True

def last_error():
    err = kernel32.GetLastError()
    return ctypes.WinError(err) if err else Exception("Unknown error (GetLastError==0)")

# ---- Hook callback ----
@LowLevelMouseProc
def mouse_proc(nCode, wParam, lParam):
    # nCode < 0 => must pass to next hook
    if nCode < 0:
        return user32.CallNextHookEx(hook_handle, nCode, wParam, lParam)

    ms = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents

    # Middle button → Ctrl+PageUp (swallow)
    if wParam == WM_MBUTTONDOWN:
        send_ctrl_pgup()
        return 1  # eat event
    if wParam == WM_MBUTTONUP:
        return 1  # eat event

    # XButtons → PageUp/PageDown (swallow both down/up)
    if wParam in (WM_XBUTTONDOWN, WM_XBUTTONUP):
        hiword = (ms.mouseData >> 16) & 0xFFFF
        if wParam == WM_XBUTTONDOWN:
            if hiword == XBUTTON1:
                send_pgup()
            elif hiword == XBUTTON2:
                send_pgdn()
        return 1  # swallow both DOWN and UP

    # Everything else → pass through
    return user32.CallNextHookEx(hook_handle, nCode, wParam, lParam)

def install_hook():
    """Try to install WH_MOUSE_LL with hMod=None, else with current module handle."""
    global hook_handle
    # Low-level hooks can be installed with hMod=None
    hook_handle = user32.SetWindowsHookExW(WH_MOUSE_LL, mouse_proc, None, 0)
    if hook_handle:
        return

    # Try again with module handle (some environments prefer this)
    hmod = kernel32.GetModuleHandleW(None)
    hook_handle = user32.SetWindowsHookExW(WH_MOUSE_LL, mouse_proc, hmod, 0)
    if hook_handle:
        return

    raise RuntimeError(f"Failed to install mouse hook: {last_error()}")

def uninstall_hook():
    global hook_handle
    if hook_handle:
        user32.UnhookWindowsHookEx(hook_handle)
        hook_handle = None

def esc_watcher():
    """Poll for ESC; when pressed, remove hook and post WM_QUIT."""
    global running
    while running:
        if user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000:
            running = False
            break
        kernel32.Sleep(50)
    uninstall_hook()
    user32.PostQuitMessage(0)

def message_loop():
    msg = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))

if __name__ == "__main__":
    print("Hook active. XButton1=PgUp, XButton2=PgDn, Middle=Ctrl+PgUp. Press ESC to quit.")
    install_hook()
    t = threading.Thread(target=esc_watcher, daemon=True)
    t.start()
    try:
        message_loop()
    finally:
        uninstall_hook()
        print("Hook removed. Bye.")
