"""List visible windows on Windows desktop."""
import ctypes
import ctypes.wintypes

# Windows API constants
user32 = ctypes.windll.user32

EnumWindows = user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
GetWindowText = user32.GetWindowTextW
GetWindowTextLength = user32.GetWindowTextLengthW
IsWindowVisible = user32.IsWindowVisible

windows = []

def enum_callback(hwnd, lParam):
    if IsWindowVisible(hwnd):
        length = GetWindowTextLength(hwnd)
        if length > 0:
            buff = ctypes.create_unicode_buffer(length + 1)
            GetWindowText(hwnd, buff, length + 1)
            title = buff.value.strip()
            if title:
                # Get process name
                pid = ctypes.wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                try:
                    import psutil
                    proc = psutil.Process(pid.value)
                    pname = proc.name()
                except:
                    pname = f"PID:{pid.value}"
                windows.append((pname, title, pid.value))
    return True

EnumWindows(EnumWindowsProc(enum_callback), 0)

# Sort by window title
windows.sort(key=lambda x: x[0].lower())

print(f"TOTAL WINDOWS VISIBLE: {len(windows)}")
print()

for pname, title, pid in windows:
    print(f"  [{pid:6d}] {pname:25s} — {title}")
