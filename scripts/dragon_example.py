"""Original 64x64 dragon recipe from the prior dragon-hoard demo. No upstream artwork."""
from PIL import Image, ImageDraw
from pathlib import Path
import json, math, random
ROOT=Path(__file__).resolve().parent
P={
'ink':'#201820','deep':'#522536','shade':'#89333c','red':'#c34c43','light':'#ed7450','shine':'#ffad68',
'wingdark':'#66313f','wing':'#a74753','winglight':'#d66d70',
'hornshadow':'#9e7550','horn':'#deb479','hornlight':'#fbe0a1',
'goldshadow':'#8c542e','gold':'#c98b35','goldlight':'#f3c452','spark':'#fff0af',
'wooddark':'#573a32','wood':'#98603f','woodlight':'#c08755','gem':'#48ac9e','gemlight':'#a3e8ca',
'ground':'#34323e','floorlight':'#403b45','floordark':'#2c2934','rock':'#54505c','rocklight':'#69616b','shadow':'#25232e',
}
P={k:tuple(bytes.fromhex(v[1:]))+(255,) for k,v in P.items()}
def blank(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
def art(im):
 d=ImageDraw.Draw(im)
 def poly(pts,c,edge=None):d.polygon(pts,fill=P[c],outline=P[edge] if edge else None)
 def line(pts,c,w=1):d.line(pts,fill=P[c],width=w)
 def rect(box,c,edge=None):d.rectangle(box,fill=P[c],outline=P[edge] if edge else None)
 def dot(x,y,c):d.point((x,y),fill=P[c])
 return poly,line,rect,dot

def dragon(i=0):
 im=blank(64,64); poly,line,rect,dot=art(im)
 # The grounded tail curves out from the haunch and curls back toward the wing.
 tail=[(41,36),(47,36),(51,41),(55,43),(58,42),(60,39),(59,35),(56,33),(56,29),(62,31),(62,36),(62,43),(59,47),(54,49),(48,48),(43,45),(39,43)]
 poly(tail,'shade','ink')
 poly([(47,38),(51,42),(55,45),(59,44),(61,41),(61,37),(59,34),(57,32),(59,32),(62,35),(61,42),(58,46),(54,47),(49,45)],'red')
 line([(50,43),(54,45),(57,45)],'light')
 # far wing, behind the neck
 poly([(26,30),(22,20),(20,14),(17,6),(24,7),(31,11),(36,17),(37,28),(31,25),(28,28)],'deep','ink')
 poly([(22,11),(27,12),(32,16),(34,22),(30,21),(27,24),(25,18)],'wingdark')
 # near wing: clear scalloped membrane between finger joints
 w=[0,0,1,1,1,0,0,0][i]
 pts=[(30,32),(31,19),(35,12-w),(40,5-w),(48,6-w),(54,11-w),(59,19),(60,26),(55,22),(51,22),(47,27),(45,23),(41,23),(37,30),(35,28)]
 poly(pts,'wingdark','ink')
 poly([(34,21),(37,13-w),(41,7-w),(47,8-w),(53,12-w),(56,18),(53,17),(48,19),(45,22),(42,19),(38,23)],'wing')
 poly([(41,9-w),(46,9-w),(51,13-w),(54,17),(48,16),(44,18)],'winglight')
 poly([(37,15-w),(40,10-w),(41,18),(38,24),(35,27)],'winglight')
 line([(33,26),(36,16-w),(41,7-w)],'light',2)
 line([(41,8-w),(46,12-w),(49,18),(47,25)],'shade')
 line([(41,8-w),(42,16),(41,22)],'shade')
 line([(47,10-w),(53,13-w),(57,20)],'red')
 # broad resting body, torso breath only (feet remain fixed)
 b=[0,0,1,1,1,1,0,0][i]
 poly([(21,33),(27,28-b),(36,28-b),(43,30-b),(49,35),(51,41),(48,47),(40,50),(28,49),(21,45),(19,39)],'shade','ink')
 poly([(23,34),(28,30-b),(36,30-b),(43,32-b),(47,36),(46,40),(39,42),(30,41),(24,39)],'red')
 poly([(29,31-b),(36,31-b),(41,33-b),(39,35),(32,35),(27,37),(24,36)],'light')
 # back scales, not noisy all-over texture
 poly([(33,30-b),(36,26-b),(39,30-b),(38,32)],'deep','ink')
 poly([(40,32-b),(43,29-b),(45,33-b),(44,35)],'shade','ink')
 # rear folded leg, claws are light and countable
 poly([(39,37),(44,36),(48,38),(51,42),(51,47),(48,50),(38,50),(35,47),(36,43)],'shade','ink')
 poly([(40,38),(44,37),(47,39),(48,43),(46,46),(39,47),(37,45),(38,41)],'red')
 line([(40,39),(43,38),(46,40)],'light')
 poly([(37,46),(43,46),(46,48),(45,50),(36,50),(34,48)],'red','ink')
 for x in [35,39,43]:
  poly([(x,48),(x+1,47),(x+2,48),(x+1,50)],'horn','ink');dot(x+1,48,'hornlight')
 # neck and belly plating
 poly([(22,22),(29,24),(32,30),(32,37),(29,42),(24,43),(19,38),(18,31)],'red','ink')
 poly([(22,29),(27,29),(29,32),(29,38),(26,42),(22,40),(20,35)],'hornshadow')
 poly([(22,29),(25,30),(26,34),(26,38),(24,40),(22,38),(21,34)],'horn')
 line([(21,33),(26,34),(28,34)],'hornshadow');line([(22,37),(26,38),(28,37)],'hornshadow')
 # planted front foreleg
 poly([(22,35),(27,37),(27,43),(24,47),(20,50),(12,50),(10,48),(11,45),(17,43),(17,38)],'shade','ink')
 poly([(21,36),(25,38),(24,43),(21,46),(15,47),(13,46),(18,44),(19,39)],'red')
 line([(20,38),(22,38),(22,41),(20,43)],'light')
 for x in [11,15,19]:
  poly([(x,48),(x+1,46),(x+2,47),(x+2,49),(x,50)],'horn','ink');dot(x+1,48,'hornlight')
 # horns: two asymmetric swept horns, rooted in the head
 h=[0,0,0,0,1,1,0,0][i]
 def hp(pts,c,e=None):poly([(x,y-h) for x,y in pts],c,e)
 def hl(pts,c,w=1):line([(x,y-h) for x,y in pts],c,w)
 hp([(13,19),(11,15),(10,10),(11,8),(14,12),(18,14),(19,18)],'hornshadow','ink')
 hp([(12,10),(14,13),(17,15),(16,17),(14,15)],'horn')
 hp([(22,19),(23,14),(28,9),(29,6),(31,7),(31,12),(28,17),(27,20)],'hornshadow','ink')
 hp([(29,8),(30,8),(30,11),(27,15),(25,17),(25,15)],'hornlight')
 hl([(24,17),(27,15),(29,12)],'horn')
 # large, readable head; front-left snout with dark lip
 hp([(13,16),(20,15),(26,17),(30,21),(30,26),(27,30),(25,34),(19,35),(14,33),(7,34),(3,31),(3,26),(6,23),(10,22),(10,19)],'red','ink')
 hp([(13,17),(20,16),(25,18),(27,20),(25,22),(18,22),(13,24),(8,25),(6,24),(11,21)],'light')
 hp([(4,28),(7,27),(15,27),(19,29),(22,28),(26,25),(28,26),(25,31),(20,34),(15,32),(7,33),(4,30)],'shade')
 hp([(5,25),(10,24),(15,25),(16,27),(12,29),(5,29)],'red')
 hp([(5,25),(9,24),(12,25),(10,26),(5,26)],'light')
 # eye in a defined dark brow socket, blink on frame 5
 hp([(13,22),(16,20),(22,20),(24,22),(22,26),(17,27),(14,26)],'deep','ink')
 hp([(15,22),(18,21),(22,22),(21,25),(17,25)],'hornlight')
 if i==5:
  hp([(15,22),(22,22),(21,25),(17,25)],'shade');hl([(16,24),(21,24)],'ink')
 else:
  hp([(17,22),(19,22),(19,25),(17,25)],'ink');hp([(17,22),(17,22)],'spark')
 hl([(13,22),(16,20),(21,20),(23,21)],'ink')
 hp([(25,20),(29,18),(32,19),(31,23),(27,24)],'shade','ink')
 hp([(27,20),(30,19),(29,22),(27,22)],'light')
 hl([(5,28),(7,28)],'ink');hl([(5,31),(10,31),(14,30),(17,30),(20,29)],'ink')
 hp([(11,31),(13,31),(12,33)],'hornlight')
 hp([(23,27),(26,26),(25,29)],'light')
 return im

