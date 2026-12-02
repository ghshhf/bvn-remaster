#!/usr/bin/env python3
"""批量扫描所有角色战斗 SWF，统计是否含 DoABC(AS3代码)、帧数、标签结构。
用于验证 A2 核心假设：角色 SWF 是纯素材容器，可用 ffdec 导出图片→替换→重打包。
"""
import os, sys, struct, zlib, lzma, collections

ROOT = r"E:\xmanbian\games_local\BleachVsNaruto-TagAssets\shared\assets\assets\packs"
TAG_DoABC, TAG_SymbolClass = 82, 76
TAG_DefineSprite, TAG_DefineBitsJPEG3, TAG_DefineBitsLossless2 = 39, 35, 36


def decompress(raw):
    sig = raw[:3]
    if sig == b'FWS':
        return raw
    if sig == b'CWS':
        return raw[:8] + zlib.decompress(raw[8:])
    if sig == b'ZWS':
        props = raw[12:17]
        lc = props[0] % 9; rem = props[0] // 9; lp = rem % 5; pb = rem // 5
        dsz = struct.unpack_from('<I', props, 1)[0]
        body = lzma.decompress(raw[17:], format=lzma.FORMAT_RAW,
                               filters=[{'id': lzma.FILTER_LZMA1, 'dict_size': dsz,
                                         'lc': lc, 'lp': lp, 'pb': pb}])
        return raw[:8] + body
    return None


def scan(path):
    raw = open(path, 'rb').read()
    data = decompress(raw)
    if data is None:
        return None
    off = 8
    nbits = data[8] >> 3
    off += (5 + nbits * 4 + 7) // 8
    fps, frames = struct.unpack_from('<HH', data, off)
    off += 4
    counts = collections.Counter()
    sprite_frames = []
    while off + 2 <= len(data):
        th = struct.unpack_from('<H', data, off)[0]; off += 2
        code = th >> 6; ln = th & 0x3f
        if ln == 0x3f:
            if off + 4 > len(data): break
            ln = struct.unpack_from('<I', data, off)[0]; off += 4
        if code == 0: break
        counts[code] += 1
        if code == TAG_DefineSprite and off + 4 <= len(data):
            sid, fc = struct.unpack_from('<HH', data, off)
            sprite_frames.append(fc)
        off += ln
    return {
        'sig': raw[:3].decode('ascii', 'replace'),
        'frames': frames, 'fps': fps / 256.0,
        'has_abc': counts[TAG_DoABC] > 0,
        'has_symbolclass': counts[TAG_SymbolClass] > 0,
        'shapes': counts[2], 'jpeg3': counts[TAG_DefineBitsJPEG3],
        'lossless2': counts[TAG_DefineBitsLossless2],
        'sounds': counts[14], 'sprites': counts[TAG_DefineSprite],
        'sprite_frames': sprite_frames,
        'decomp_kb': round(len(data) / 1024),
    }


def main():
    files = [os.path.join(dp, fn) for dp, _, fns in os.walk(ROOT)
             for fn in fns if fn.lower().endswith('.swf')]
    print("Total SWF: %d" % len(files))
    results = []
    errors = []
    for p in files:
        try:
            r = scan(p)
            if r:
                r['rel'] = os.path.relpath(p, ROOT)
                results.append(r)
            else:
                errors.append((p, 'unknown compression'))
        except Exception as e:
            errors.append((p, str(e)[:80]))
    withabc = [r for r in results if r['has_abc']]
    withsym = [r for r in results if r['has_symbolclass']]
    print("Parsed: %d  Errors: %d" % (len(results), len(errors)))
    print("SWF with DoABC (AS3 code): %d" % len(withabc))
    for r in withabc[:10]:
        print("   ", r['rel'])
    print("SWF with SymbolClass: %d" % len(withsym))
    # 角色 SWF 单独统计
    fighters = [r for r in results if 'fighters\\' in r['rel']]
    print("\nFighter SWFs: %d" % len(fighters))
    print("  with DoABC: %d" % sum(1 for r in fighters if r['has_abc']))
    print("  frames distribution: %s" % dict(collections.Counter(r['frames'] for r in fighters)))
    print("  max sprite frames: %s" % max((max(r['sprite_frames']) if r['sprite_frames'] else 0) for r in fighters) if fighters else 'n/a')
    print("  sprite-containing: %d" % sum(1 for r in fighters if r['sprites'] > 0))
    print("  avg decomp KB: %d" % (sum(r['decomp_kb'] for r in fighters) // max(1, len(fighters))))
    if errors:
        print("\nErrors (first 10):")
        for p, e in errors[:10]:
            print("   ", os.path.basename(p), e)


if __name__ == '__main__':
    main()
