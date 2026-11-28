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

def health_atlas(frame, strip):
    """Keep the retail end caps and store both meter states in one TMEM upload."""
    rail = Image.new("RGB", (72, 14))
    slices = [(0, 8, 0, 8), (8, frame.width - 8, 8, 64), (frame.width - 8, frame.width, 64, 72)]
    for left, right, x, end in slices:
        source = frame.crop((left, 0, right, frame.height))
        rail.paste(source.resize((end - x, 14), Image.Resampling.LANCZOS), (x, 0))

    rail.paste((50, 31, 22), (8, 4, 64, 11))
    for cell in range(5):
        x = 9 + 11 * cell
        rail.paste((77, 51, 41), (x, 5, x + 10, 10))
    full = rail.copy()
    gradient = strip.resize((54, 5), Image.Resampling.LANCZOS)
    for segment in range(5):
        x = 11 * segment
        full.paste(gradient.crop((x, 0, x + 10, 5)), (9 + x, 5))

    atlas = Image.new("RGB", (72, 28))
    atlas.paste(rail, (0, 0))
    atlas.paste(full, (0, 14))
    return atlas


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
    meter = health_atlas(retail_bitmap("HEALTHFR.BMP"), retail_bitmap("HEALTH2.BMP"))
    meter.save(args.output/"health.png")
    (args.output/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
if __name__=='__main__':main()
