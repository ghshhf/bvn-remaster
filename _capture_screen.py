# -*- coding: utf-8 -*-
"""把游戏窗口置前, 用屏幕 DC 抓指定窗口区域(绕过 AIR GPU PrintWindow 黑屏)."""
import ctypes, ctypes.wintypes as wt, sys, time
from PIL import ImageGrab

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

def find_game():
    res = []
    def cb(hwnd, lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n+1)
        user32.GetWindowTextW(hwnd, buf, n+1)
        if '死神' in buf.value and '火影' in buf.value:
            res.append(hwnd)
        return True
    user32.EnumWindows(EnumWindowsProc(cb), 0)
    return res

hwnds = find_game()
if not hwnds:
    print("NO_GAME_WINDOW"); sys.exit(1)
hwnd = hwnds[0]
# 恢复+置前
user32.ShowWindow(hwnd, 9)  # SW_RESTORE
user32.SetForegroundWindow(hwnd)
time.sleep(1.5)
r = wt.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(r))
box = (r.left, r.top, r.right, r.bottom)
print("rect=", box)
out = sys.argv[1] if len(sys.argv)>1 else r'E:\xmanbian\games_local\oc_face_live.png'
img = ImageGrab.grab(bbox=box, all_screens=True)
img.save(out)
print("SAVED", out, img.size)
