"""Lay out the Korean back patch in the inspector's bind-pose UV space."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os
def build():
    target=Path(__file__).resolve().parents[1]/'SourceArt/Press/Crew/Operator/T_InspectorPatch.png'
    fabric=Image.new('RGB',(512,192),'#081c32')
    d=ImageDraw.Draw(fabric)
    d.rounded_rectangle([6,6,505,185],10,width=8,outline='#ceef54')
    f=ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts/malgunbd.ttf'),107)
    d.text((256,86),'안전점검',font=f,anchor='mm',fill='#f4f9f7',stroke_width=2)
    fabric.save(target,compress_level=9)
    print('Inspector patch',target)
if __name__=='__main__':build()
