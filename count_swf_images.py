# -*- coding: utf-8 -*-
import re, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
for t in ['DefineBitsLossless2Tag','DefineBitsJPEG3Tag','DefineBitsTag','DefineBitsJPEG2Tag']:
    print(t, len(re.findall(r'<item type="' + t + r'"', s)))
m = re.search(r'<item type="DefineBitsLossless2Tag"[^>]*>', s)
print('sample lossless2:', (m.group(0)[:500] if m else 'none'))
m2 = re.search(r'<item type="DefineBitsJPEG3Tag"[^>]*>', s)
print('sample jpeg3:', (m2.group(0)[:300] if m2 else 'none'))
