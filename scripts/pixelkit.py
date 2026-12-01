"""Integer-grid raster primitives, layer compositing, and engine-neutral exports.
Requires Python 3.10+ and Pillow. No network, AI service, or GPU.
Coordinates are inclusive for rect; all geometry is native pixel coordinates.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor, ImageFilter
import json


def require_int(value, name='coordinate'):
    if type(value) is not int:
        raise ValueError(f'{name} must be integer: {value!r}')
    return value


def rgba(value):
    if not isinstance(value, str) or len(value) != 7 or not value.startswith('#'):
        raise ValueError('Colors must be #RRGGBB')
    return ImageColor.getrgb(value) + (255,)


class PixelCanvas:
    """Explicit drawing at native size, with strict coordinate bounds."""
    def __init__(self, size, palette, image=None):
        self.w, self.h = map(require_int, size)
        if not (1 <= self.w <= 1024 and 1 <= self.h <= 1024):
            raise ValueError('Canvas dimensions must be 1..1024')
        self.palette = dict(palette)
        for v in self.palette.values(): rgba(v)
        self.image = Image.new('RGBA', size) if image is None else image.copy()
        if self.image.mode != 'RGBA' or self.image.size != tuple(size):
            raise ValueError('Layer must be RGBA and match size')
        self.d = ImageDraw.Draw(self.image)

    def color(self, key):
        if key not in self.palette:
            raise ValueError(f'Unknown color {key!r}')
        return rgba(self.palette[key])

    def pt(self, p):
        x, y = map(require_int, p)
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise ValueError(f'Pixel outside canvas: {(x,y)}')
        return x, y

    def dot(self, x, y, c):
        self.d.point(self.pt((x,y)), fill=self.color(c))
        return self

    def rect(self, box, c, edge=None):
        a, b, x, y = box
        self.d.rectangle([self.pt((a,b)), self.pt((x,y))], fill=self.color(c),
                         outline=self.color(edge) if edge else None)
        return self

    def poly(self, pts, c, edge=None):
        pts = [self.pt(p) for p in pts]
        if len(pts) < 3: raise ValueError('Polygon needs at least three points')
        self.d.polygon(pts, fill=self.color(c), outline=self.color(edge) if edge else None)
        return self

    def line(self, pts, c, width=1):
        require_int(width, 'width')
        if width < 1: raise ValueError('Line width must be positive')
        self.d.line([self.pt(p) for p in pts], fill=self.color(c), width=width)
        return self

    def matrix(self, rows, legend, origin=(0,0)):
        """Place hand-authored pixel strings. '.' always means transparent/skip."""
        if not rows or not rows[0] or any(len(s)!=len(rows[0]) for s in rows):
            raise ValueError('Matrix must be nonempty and rectangular')
        x0,y0=map(require_int,origin)
        self.pt((x0,y0)); self.pt((x0+len(rows[0])-1,y0+len(rows)-1))
        for y,row in enumerate(rows):
            for x,s in enumerate(row):
                if s != '.': self.dot(x+x0,y+y0,legend[s])
        return self

    def layer(self):
        return PixelCanvas((self.w,self.h),self.palette)

    def composite(self, layer, offset=(0,0), *, allow_clip=False):
        im=layer.image if isinstance(layer,PixelCanvas) else layer
        x,y=map(require_int,offset)
        if im.mode!='RGBA': raise ValueError('Composite source must be RGBA')
        bbox=im.getbbox()
        if bbox and not allow_clip and (x+bbox[0]<0 or y+bbox[1]<0 or x+bbox[2]>self.w or y+bbox[3]>self.h):
            raise ValueError('Layer content would clip')
        self.image.alpha_composite(im,(x,y))
        return self

    def outline(self, key='ink', thickness=1, mode='square'):
        """Add outline outside visible pixels, not between every shape.
        square uses 8 neighbors; cross uses 4. Requires room inside canvas.
        """
        require_int(thickness,'thickness')
        if thickness not in (1,2,3): raise ValueError('Supported thickness: 1..3')
        if mode not in ('square','cross'): raise ValueError('Invalid outline mode')
        mask=self.image.getchannel('A'); bounds=mask.getbbox()
        if bounds and (min(bounds[0],bounds[1],self.w-bounds[2],self.h-bounds[3])<thickness):
            raise ValueError('Not enough padding for outline')
        if mode=='square':
            expanded=mask.filter(ImageFilter.MaxFilter(2*thickness+1))
        else:
            expanded=mask.copy()
            pix=expanded.load()
            for y in range(self.h):
                for x in range(self.w):
                    if mask.getpixel((x,y)):
                        for dy in range(-thickness,thickness+1):
                            for dx in range(-thickness,thickness+1):
                                if abs(dx)+abs(dy)<=thickness and 0<=x+dx<self.w and 0<=y+dy<self.h:
                                    pix[x+dx,y+dy]=255
        out=Image.new('RGBA',self.image.size,self.color(key)); out.putalpha(expanded)
        out.alpha_composite(self.image)
        self.image=out; self.d=ImageDraw.Draw(self.image)
        return self

    def flip(self):
        return PixelCanvas((self.w,self.h),self.palette,self.image.transpose(Image.Transpose.FLIP_LEFT_RIGHT))

    def save(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True); self.image.save(path)


def pixel_preview(im, scale=4, background='#bcb9ae'):
    require_int(scale,'scale')
    if scale<1: raise ValueError('Scale must be a positive integer')
    bg=Image.new('RGBA',im.size,background); bg.alpha_composite(im.convert('RGBA'))
    return bg.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST).convert('RGB')


def write_sheet(frames, path, durations, *, cols=None, anchor=None, loop=True, clip_id='idle', direction='south', sockets=None):
    """Export full untrimmed equal-size frames and exact per-frame metadata.
    Optional sockets is a per-frame dict {name:[x,y]}; must share clip frame count.
    No rotation, trimming, filtering, padding insertion or engine-specific promises.
    """
    ims=[f.image if isinstance(f,PixelCanvas) else f for f in frames]
    if not ims: raise ValueError('No frames')
    w,h=ims[0].size
    if any(i.size!=(w,h) or i.mode!='RGBA' for i in ims): raise ValueError('Frame size/mode mismatch')
    if len(durations)!=len(ims) or any(type(d)!=int or d<=0 for d in durations): raise ValueError('Invalid durations')
    cols=len(ims) if cols is None else require_int(cols,'cols')
    if cols<1: raise ValueError('Invalid columns')
    anchor=list(anchor or (w//2,h-1))
    def check_socket(p):
        if len(p)!=2 or any(type(v)!=int for v in p) or not (0<=p[0]<=w and 0<=p[1]<=h): raise ValueError(f'Invalid point: {p}')
    check_socket(anchor)
    if sockets is not None:
        if len(sockets)!=len(ims): raise ValueError('Socket count mismatch')
        for m in sockets:
            for p in m.values(): check_socket(p)
    sheet=Image.new('RGBA',(w*cols,h*((len(ims)+cols-1)//cols)))
    records=[]
    for i,(im,duration) in enumerate(zip(ims,durations)):
        x,y=(i%cols)*w,(i//cols)*h; sheet.paste(im,(x,y))
        r={'rect':[x,y,w,h],'duration_ms':duration}
        if sockets is not None:r['sockets_px']=sockets[i]
        records.append(r)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);sheet.save(path)
    meta={'schema_version':1,'clip_id':clip_id,'direction':direction,'image':path.name,'frame_size':[w,h],
          'anchor_px':anchor,'loop':bool(loop),'frames':records}
    path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
    return meta


def write_gif(frames,path,durations,scale=4,background='#bcb9ae'):
    ims=[pixel_preview(f.image if isinstance(f,PixelCanvas) else f,scale,background) for f in frames]
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    ims[0].save(path,save_all=True,append_images=ims[1:],duration=durations,loop=0,disposal=2,optimize=False)
