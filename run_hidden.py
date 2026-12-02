# -*- coding: utf-8 -*-
"""
无窗口启动游戏做验证：SW_HIDE 隐藏窗口，游戏逻辑/AI 日志照常跑。
静音方式：在游戏目录放 silent.txt，游戏启动时把自身音量设为 0（不碰系统音量）。
用法:
  py run_hidden.py start   # 隐藏启动 + 游戏内静音
  py run_hidden.py status  # 看进程 + 日志落点 + 窗口可见性
  py run_hidden.py stop    # 关进程 + 删 silent.txt
  py run_hidden.py sound_on  # 恢复游戏声音（删 silent.txt，不动系统）
"""
import os, sys, subprocess, time

GAME = r'E:\xmanbian\games_local\bvn_patched_game'
EXE = os.path.join(GAME, 'FighterTester.exe')
APP = os.path.join(os.environ.get('APPDATA', ''), 'net.play5d.obvn', 'Local Store')
AILOG = os.path.join(APP, 'ai_debug.log')
RECORD = os.path.join(GAME, 'watch_record.log')
SILENT = os.path.join(GAME, 'silent.txt')

PS = ['powershell', '-NoProfile', '-Command']


def ps(cmd):
    out = subprocess.run(PS + [cmd], capture_output=True, text=True)
    return out.stdout.strip()


def game_info():
    """返回 [(pid, hwnd, title)]"""
    cmd = ("Get-CimInstance Win32_Process -Filter \"Name = 'FighterTester.exe'\" | "
           "ForEach-Object { \"$($_.ProcessId)|$($_.MainWindowHandle)|$($_.MainWindowTitle)\" }")
    res = []
    for line in ps(cmd).splitlines():
        parts = line.split('|', 2)
        if len(parts) == 3 and parts[0].strip().isdigit():
            res.append((int(parts[0]), parts[1].strip(), parts[2].strip()))
    return res


def set_silent(on):
    if on:
        with open(SILENT, 'w', encoding='ascii') as f:
            f.write('1')
    elif os.path.exists(SILENT):
        os.remove(SILENT)


def start():
    info = game_info()
    if info:
        print('already running:', [x[0] for x in info], '-> skip (AIR single instance)')
    else:
        set_silent(True)  # 游戏内静音，不动系统音量
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0  # SW_HIDE
        flags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
        subprocess.Popen([EXE], cwd=GAME, startupinfo=si, creationflags=flags,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print('started hidden (game-muted via silent.txt, system volume untouched)')
    time.sleep(12)
    show_status()


def show_status():
    info = game_info()
    if not info:
        print('pids: NONE')
    for pid, hwnd, title in info:
        visible = 'VISIBLE' if hwnd and hwnd != '0' else 'HIDDEN (no window handle)'
        print('pid=%d  hwnd=%s  %s  title=%s' % (pid, hwnd, visible, title))
    print('silent.txt:', 'present (game muted)' if os.path.exists(SILENT) else 'absent (game sound on)')
    for f in (AILOG, RECORD):
        if os.path.exists(f):
            print(os.path.basename(f), os.path.getsize(f), 'B', time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(f))))
        else:
            print(os.path.basename(f), 'MISSING')


def stop():
    info = game_info()
    for pid, _, _ in info:
        ps("Get-Process -Id %d -ErrorAction SilentlyContinue | ForEach-Object { $_.CloseMainWindow() | Out-Null }" % pid)
    time.sleep(2)
    print('remaining:', [x[0] for x in game_info()])
    set_silent(False)
    print('silent.txt removed; system volume was never touched')


def sound_on():
    set_silent(False)
    print('game sound ON for next launch (system volume untouched)')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    {'start': start, 'status': show_status, 'stop': stop, 'sound_on': sound_on}.get(cmd, show_status)()
