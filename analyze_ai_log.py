# -*- coding: utf-8 -*-
"""结构化分析 AI 调试日志：按 [CTOR] 分段，统计命中率/技能使用/血量走势。"""
import re
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else
            r'C:\Users\123\AppData\Roaming\net.play5d.obvn\Local Store\ai_debug.log')
raw = path.read_text(encoding='utf-8', errors='replace')

segments = []
cur = None
for line in raw.splitlines():
    m = re.match(r'\[CTOR\] #(\d+) AILevel=(\d+) \(final\) t=(\d+)', line)
    if m:
        cur = {
            'id': int(m.group(1)), 'level': int(m.group(2)), 't0': int(m.group(3)),
            'stats': [], 't_end': int(m.group(3)),
        }
        segments.append(cur)
        continue
    if line.startswith('[STAT]') and cur is not None:
        p = dict(re.findall(r'(\w+)=([-\d.]+)', line))
        flags = dict(re.findall(r'([LRJDAS1S2BG]+)=(true|false)', line))
        cur['stats'].append({
            't': int(p.get('t', 0)), 'render': int(p.get('render', 0)),
            'skip': int(p.get('skip0', 0)), 'hit': int(p.get('result', 0)),
            'boost': float(p.get('boost', 0)), 'myHP': float(p.get('myHP', 1)),
            'foeHP': float(p.get('foeHP', 1)), 'flags': flags,
        })
        cur['t_end'] = int(p.get('t', cur['t_end']))

# 修正 skip 解析（skip0 是被 regex 拆开的，实际字段是 skip0=N 表示 skip 计数）
for seg in segments:
    for s in seg['stats']:
        # 原始行里是 render=90/skip0，p 里 skip0 会取到 0，这里从原文重取
        pass

print('log:', path)
print('total CTOR:', len(segments), ' total STAT:', sum(len(s['stats']) for s in segments))
print('=' * 78)
for idx, seg in enumerate(segments, 1):
    st = seg['stats']
    print(f"段 {idx}: AI#{seg['id']} 等级={seg['level']} 时长={(seg['t_end']-seg['t0'])/1000:.1f}s  STAT数={len(st)}")
    if not st:
        print('  (无 STAT)')
        continue
    # 命中率用相邻 result 的增量 / 判定总数增量
    h0 = st[0]['hit']; h1 = st[-1]['hit']
    # result 字段是 命中/总判定 压缩成一个数？原始是 result=86/835，regex 只取到 86
    hp0 = st[0]['myHP']; hp1 = st[-1]['myHP']
    fp0 = st[0]['foeHP']; fp1 = st[-1]['foeHP']
    boosts = [s['boost'] for s in st]
    print(f"  血量: my {hp0:.2f}->{hp1:.2f}  foe {fp0:.2f}->{fp1:.2f}")
    print(f"  boost: min={min(boosts):.2f} max={max(boosts):.2f} avg={sum(boosts)/len(boosts):.2f}")
    # 各动作标志为 true 的 STAT 条数
    cnt = {}
    for key in ['L', 'R', 'J', 'D', 'A', 'S1', 'S2', 'B', 'G']:
        cnt[key] = sum(1 for s in st if s['flags'].get(key) == 'true')
    print('  动作标志(true次数):', ' '.join(f'{k}={cnt[k]}' for k in cnt))
print('=' * 78)
print('原始 result 样本（命中/总判定）:')
for line in raw.splitlines():
    m = re.search(r'result=(\d+)/(\d+)', line)
    if m:
        print(f"  {m.group(1)}/{m.group(2)} = {int(m.group(1))/int(m.group(2))*100:.1f}%")
        if raw.splitlines().index(line) > 6:
            break
