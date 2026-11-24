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
    (args.output/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
if __name__=='__main__':main()
