import os, glob
from PIL import Image
d=r"E:\xmanbian\games_local\bvn_godot_tools_tmp"
for f in glob.glob(os.path.join(d,"**","*"),recursive=True):
    if os.path.isfile(f):
        try:
            im=Image.open(f)
            print(os.path.relpath(f,d), im.size, im.mode, os.path.getsize(f))
        except Exception as e:
            print(os.path.relpath(f,d),"NOIMG",os.path.getsize(f))