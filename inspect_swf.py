#!/usr/bin/env python3
"""只读解析 SWF（含 CWS 解压）头部与标签结构，判断角色动画 SWF 可重建性。"""
import struct, sys, os, collections, zlib

TAGNAMES = {0:'End',1:'ShowFrame',2:'DefineShape',6:'DefineBits',7:'DefineButton',
  9:'SetBackgroundColor',12:'DoAction',14:'DefineSound',15:'StartSound',
  18:'SoundStreamHead',19:'SoundStreamBlock',20:'DefineBitsLossless',
  21:'DefineBitsJPEG2',26:'DefineMovieClip',35:'DefineBitsJPEG3',
  39:'DefineSprite',43:'FrameLabel',45:'SoundStreamHead2',46:'DefineMorphShape',
  48:'DefineFont2',56:'ExportAssets',60:'DefineBitsLossless2',
  63:'DefineEditText',64:'EnableDebugger2',65:'ScriptLimits',66:'SetTabIndex',
  69:'FileAttributes',70:'PlaceObject3',73:'DefineFontAlignZones',74:'CSMTextSettings',
  75:'DefineFont3',76:'SymbolClass',77:'Metadata',82:'DoABC',83:'DefineShape4',
  84:'DefineMorphShape2',86:'DefineSceneAndFrameLabelData',87:'DefineBinaryData',
  88:'DefineFontName',90:'StartSound2'}

def parse(path, max_tags=60, detail=False):
    raw = open(path, 'rb').read()
    sig = raw[:3].decode('ascii', 'replace')
    ver = raw[3]
    declen = struct.unpack_from('<I', raw, 4)[0]
    if sig == 'CWS':
        data = raw[:8] + zlib.decompress(raw[8:])
    elif sig == 'ZWS':
        try:
            import lzma
            # ZWS = 8B头 + 4B压缩长度 + 5B LZMA props + RAW LZMA 数据
            props = raw[12:17]
            lc = props[0] % 9; rem = props[0] // 9; lp = rem % 5; pb = rem // 5
            dictsz = struct.unpack_from('<I', props, 1)[0]
            filters = [{'id': lzma.FILTER_LZMA1, 'dict_size': dictsz,
                        'lc': lc, 'lp': lp, 'pb': pb}]
            body = lzma.decompress(raw[17:], format=lzma.FORMAT_RAW, filters=filters)
            data = raw[:8] + body  # body 从第8字节起（RECT...）
        except Exception as e:
            print(f'{path}: LZMA err {e}'); return
    else:
        data = raw
    off = 8
    nbits = data[8] >> 3
    rectbytes = (5 + nbits * 4 + 7) // 8
    off = 8 + rectbytes
    fps_raw, frames = struct.unpack_from('<HH', data, off)
    fps = fps_raw / 256.0
    off += 4
    tags = []
    counts = collections.Counter()
    i = 0
    while off + 2 <= len(data):
        th = struct.unpack_from('<H', data, off)[0]; off += 2
        code = th >> 6; l = th & 0x3f
        if l == 0x3f:
            if off + 4 > len(data): break
            l = struct.unpack_from('<I', data, off)[0]; off += 4
        if code == 0:
            counts[code] += 1
            tags.append((code, l, off, None)); break
        counts[code] += 1
        payload = data[off:off+min(l,80)] if detail else None
        tags.append((code, l, off, payload))
        off += l; i += 1
        if i >= max_tags: break
    print(f'=== {os.path.basename(path)}  sig={sig} ver={ver} declen={declen} raw={len(raw)} decomp={len(data)}')
    print(f'frames={frames} fps={fps:.2f}  tags_parsed={len(tags)}')
    print('tag counts: ' + ', '.join(f'{TAGNAMES.get(c,str(c))}={n}' for c,n in sorted(counts.items())))
    if detail:
        for c,l,o,p in tags[:30]:
            extra = ''
            if c == 76 and p:  # SymbolClass
                extra = ' ' + repr(p[:min(l,60)])
            elif c == 56 and p:
                extra = ' ' + repr(p[:min(l,60)])
            elif c == 39 and p:  # DefineSprite
                sid, fc = struct.unpack_from('<HH', p, 0)
                extra = f' spriteId={sid} frameCount={fc}'
            elif c == 64 and p:
                extra = ' ' + repr(p[:min(l,50)])
            print(f'  {str(TAGNAMES.get(c,c)):24s}({c:3d}) len={l:8d} @0x{o:x}{extra}')
    return counts

if __name__ == '__main__':
    detail = '--detail' in sys.argv
    paths = [a for a in sys.argv[1:] if a != '--detail']
    for p in paths:
        try: parse(p, detail=detail)
        except Exception as e: print(f'{p}: ERR {e}')
