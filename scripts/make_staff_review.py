"""Recreate the same-scale passive-staff vs active-staff review board."""
from pathlib import Path
from PIL import Image, ImageDraw

def main():
    root=Path(__file__).resolve().parent.parent/'assets'
    old=root/'benchmark-v35/mage';new=root/'benchmark-v36/mage'
    b=Image.new('RGB',(960,480),'#202a31');d=ImageDraw.Draw(b)
    d.text((12,10),'MAGE / PASSIVE STAFF VS ACTIVE STAFF / SAME NATIVE SCALE',fill='white')
    for row,base in enumerate((old,new)):
        with Image.open(base/'action-east.png') as src:sh=src.convert('RGBA')
        with Image.open(base/'optional-fx.png') as src:fx=src.convert('RGBA')
        d.text((12,32+row*222),('V3.5 / OFF-HAND CAST' if row==0 else 'V3.6 / STAFF-FOCUSED CAST'),fill='#d1e4ea')
        for col,i in enumerate((0,2,4,5)):
            box=(i*80,0,(i+1)*80,64);frame=sh.crop(box);bg=Image.new('RGBA',(80,64),'#737f7e');bd=ImageDraw.Draw(bg)
            bd.rectangle((0,48,79,63),fill='#414e4d');bd.line((0,48,79,48),fill='#a3a898');bg.alpha_composite(frame);bg.alpha_composite(fx.crop(box))
            b.paste(bg.resize((240,192),Image.Resampling.NEAREST),(col*240,49+row*222));d.text((col*240+8,241+row*222),('READY','CHARGE','CAST','FOLLOW')[col],fill='white')
    b.save(root/'benchmark-v36/staff-compare.png')
if __name__=='__main__':main()
