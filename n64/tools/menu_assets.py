#!/usr/bin/env python3
"""Convert the player's retail menu artwork, without modifying the extraction."""
from pathlib import Path
from io import BytesIO
import argparse
import hashlib
import json
import sys
from PIL import Image, ImageEnhance
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.formats.wpr import WprArchive

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('retail',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    archive=WprArchive((args.retail/'DATA/main.wpr').read_bytes())
    inputs={}
    for name,target,size in [('TITLEB.BMP','title',(320,240)),('BACKTILE.BMP','stone',(64,64))]:
        data=archive.read(name);inputs[name]=hashlib.sha256(data).hexdigest()
        image=Image.open(BytesIO(data)).convert('RGB').resize(size,Image.Resampling.LANCZOS)
        if target=='stone':image=ImageEnhance.Brightness(image).enhance(.30)
        image.save(args.output/(target+'.png'))
    def retail_bitmap(name):
        data=archive.read(name)
        inputs[name]=hashlib.sha256(data).hexdigest()
        return Image.open(BytesIO(data)).convert("RGB")

    # The original level portrait sits inside its own carved 80px tile.
    tile=retail_bitmap("LEVFRAME.BMP")
    tile.paste(retail_bitmap("LVICON0.BMP"),(8,8))
    tile.save(args.output/"temple.png")
    hat=retail_bitmap("HAT.BMP").convert("RGBA")
    hat.putalpha(hat.convert("RGB").convert("L").point(lambda v: 255 if v else 0))
    hat.resize((24,24),Image.Resampling.LANCZOS).save(args.output/"hat.png")
    (args.output/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
if __name__=='__main__':main()
