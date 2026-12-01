from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

# Native 32x32 sprite; every shape is drawn directly onto the pixel grid.
OUT = Path(__file__).resolve().parent
im = Image.new('RGBA', (32, 32))
d = ImageDraw.Draw(im)
P = {
    'ink':'#17151d', 'hair':'#49313a', 'hair_light':'#76504a',
    'skin':'#e4aa78', 'skin_light':'#ffd099', 'skin_shadow':'#b6755d',
    'cloak':'#64724b', 'cloak_light':'#87965c', 'cloak_dark':'#414a37',
    'leather':'#805540', 'leather_light':'#ad7851', 'leather_dark':'#503b35',
    'scarf':'#b94f43', 'scarf_light':'#e57958', 'scarf_dark':'#73333a',
    'pants':'#4d4b59', 'boot':'#352a30', 'gold':'#d9ab61', 'light':'#ffe6a0',
}

def poly(points, color): d.polygon(points, fill=P[color])
def rect(box, color): d.rectangle(box, fill=P[color])
def line(points, color): d.line(points, fill=P[color], width=1)

# Cape, legs, and boots. The small overlap gives the character a 3/4 pose.
poly([(10,13),(20,13),(23,22),(19,24),(16,22),(11,24),(8,21)],'cloak_dark')
poly([(11,21),(16,21),(16,27),(11,27)],'pants')
poly([(17,21),(21,21),(21,27),(17,27)],'pants')
rect((10,26,15,28),'boot'); rect((17,26,22,28),'boot')
line([(11,26),(14,26)],'leather'); line([(18,26),(21,26)],'leather')
# Torso and arms.
poly([(11,13),(20,13),(21,16),(20,22),(12,22),(10,18)],'leather')
poly([(9,14),(12,14),(12,18),(10,20),(8,19),(8,16)],'cloak')
poly([(20,14),(22,15),(23,18),(22,20),(20,19)],'leather_dark')
rect((8,19,10,21),'boot'); rect((21,19,23,21),'boot')
poly([(9,14),(12,12),(16,14),(14,17),(10,17)],'cloak_light')
line([(10,17),(13,17),(15,15)],'cloak_dark')
rect((13,20,20,21),'leather_dark'); rect((16,20,17,21),'gold')
line([(19,14),(17,16),(15,18),(13,19)],'leather_dark')
line([(19,15),(17,17),(15,19)],'leather_light')
# Side satchel with an ink separator.
poly([(7,20),(12,20),(13,24),(11,25),(7,24)],'ink')
rect((8,21,11,24),'leather'); rect((8,21,11,22),'leather_light')
rect((10,22,10,23),'gold')
# Lantern hanging off the right hand.
poly([(23,20),(25,20),(25,22),(26,23),(26,26),(22,26),(22,23),(23,22)],'ink')
rect((23,23,25,25),'gold'); rect((24,23,24,24),'light')
rect((23,22,25,22),'leather_dark')
# Head: large shape, simple face and deliberate clusters.
poly([(10,5),(12,3),(18,3),(21,5),(22,9),(21,12),(19,14),(13,14),(10,11),(9,8)],'hair')
poly([(12,7),(19,7),(21,9),(21,11),(19,13),(13,13),(11,11),(11,9)],'skin')
rect((12,9,12,11),'skin_shadow'); line([(13,12),(18,12)],'skin_light')
# Fringe and silhouette.
poly([(10,5),(13,4),(19,4),(21,6),(21,8),(18,7),(16,10),(15,7),(12,9),(10,9)],'hair')
poly([(11,5),(13,4),(17,4),(15,5),(12,7),(11,7)],'hair_light')
rect((14,9,14,10),'ink'); rect((19,9,19,10),'ink')
# Scarf: a small, strong red accent, kept separate from the face.
poly([(11,13),(14,14),(19,14),(21,12),(21,15),(18,17),(13,16),(11,15)],'scarf_dark')
poly([(11,13),(15,14),(19,14),(21,13),(20,15),(17,16),(13,15)],'scarf')
line([(13,14),(16,15),(19,14)],'scarf_light')
# A crisp one-pixel outer outline, no antialiasing.
a = im.getchannel('A')
outline = Image.new('RGBA', im.size, P['ink'])
outline.putalpha(a.filter(ImageFilter.MaxFilter(3)))
outline.alpha_composite(im)
outline.save(OUT / 'scavenger_32x32.png')
# Nearest-neighbor preview on a light neutral background, not part of sprite.
preview = Image.new('RGBA', (32, 32), '#c5c3b6')
preview.alpha_composite(outline)
preview.resize((384, 384), Image.Resampling.NEAREST).convert('RGB').save(OUT / 'scavenger_preview.png')
