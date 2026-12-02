#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 Real-ESRGAN x4plus 对原版背景批量超分。纯 torch + PIL，无 basicsr 依赖。"""
import os, sys, time
import torch
import numpy as np
from PIL import Image
from rrdbnet import RRDBNet

MODEL = r'D:\bvn_rl\_models\RealESRGAN_x4plus.pth'
IN_DIR = r'E:\xmanbian\games_local\_sr_work\orig_bg2'
OUT_DIR = r'E:\xmanbian\games_local\_sr_work\sr_bg2'
os.makedirs(OUT_DIR, exist_ok=True)

def load_model():
    net = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    sd = torch.load(MODEL, map_location='cpu', weights_only=True)
    # 兼容 basicsr 的 'params.' 前缀
    if 'params_ema' in sd:
        sd = sd['params_ema']
    elif 'params' in sd:
        sd = sd['params']
    sd = {k.replace('params.', ''): v for k, v in sd.items()}
    net.load_state_dict(sd, strict=True)
    net.eval()
    return net

@torch.no_grad()
def upscale(net, img, scale=4):
    arr = np.array(img.convert('RGB')).astype(np.float32) / 255.0
    t = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0).contiguous()
    out = net(t)
    out = out.squeeze(0).clamp(0, 1).permute(1, 2, 0).cpu().numpy()
    return Image.fromarray((out * 255).round().astype(np.uint8))

if __name__ == '__main__':
    names = sys.argv[1:] if len(sys.argv) > 1 else [f[:-4] for f in os.listdir(IN_DIR) if f.endswith('.png')]
    print('loading model...', flush=True)
    net = load_model()
    print('model loaded', flush=True)
    for name in names:
        src = os.path.join(IN_DIR, name + '.png')
        dst = os.path.join(OUT_DIR, name + '.png')
        if not os.path.exists(src):
            print(f'  {name}: MISSING', flush=True)
            continue
        t0 = time.time()
        im = Image.open(src)
        out = upscale(net, im)
        out.save(dst)
        print(f'  {name}: {im.width}x{im.height} -> {out.width}x{out.height}  {time.time()-t0:.1f}s', flush=True)
    print('DONE', flush=True)
