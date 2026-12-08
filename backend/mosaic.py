from PIL import Image, ImageOps, ImageStat
from pathlib import Path
import os

def build_mosaic(target, photos, output, cols=24, rows=14, blend=.22):
    if not photos:raise ValueError('No eligible images')
    tile=100; size=(cols*tile,rows*tile)
    with Image.open(target) as src:base=ImageOps.fit(src.convert('RGB'),size)
    tiles=[];colors=[]
    for p in photos:
        with Image.open(p) as im:
            t=ImageOps.fit(im.convert('RGB'),(tile,tile));tiles.append(t);colors.append(ImageStat.Stat(t).mean)
    usage=[0]*len(tiles);placed=[];result=Image.new('RGB',size)
    for y in range(rows):
        for x in range(cols):
            box=(x*tile,y*tile,(x+1)*tile,(y+1)*tile);rgb=ImageStat.Stat(base.crop(box)).mean
            neighbors=set(([placed[-1]] if x else [])+([placed[-cols]] if y else []))
            k=min(range(len(tiles)),key=lambda i:sum((a-b)**2 for a,b in zip(rgb,colors[i]))+usage[i]*900+(40000 if i in neighbors and len(tiles)>1 else 0))
            result.paste(tiles[k],box[:2]);usage[k]+=1;placed.append(k)
    result=Image.blend(result,base,blend);p=Path(output);tmp=p.with_suffix('.tmp');result.save(tmp,'JPEG',quality=94);os.replace(tmp,p)
    return {'tiles':cols*rows,'unique_used':len(set(placed))}
