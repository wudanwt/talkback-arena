"""Deterministic portrait extraction from verified original concept PNGs.
Outputs are deliberately separate from SVG fallback resources.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image, ImageDraw, ImageChops
from scipy.ndimage import label, binary_dilation

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/original"
OUTPUT = ROOT / "client/cocos/assets/resources/art_v2"
# Coordinates in original source pixels. Actual expressions, not invented variants.
RECTS = {
 "player_a": {"neutral":(35,150,312,500),"annoyed":(748,162,1086,500),"surprised":(0,580,317,931),"smile":(747,605,1086,936)},
 "boss": {"neutral":(10,219,256,539),"smile":(779,213,1080,539),"surprised":(8,650,331,981),"annoyed":(758,655,1086,980)},
 "blamer": {"neutral":(25,248,278,582),"worried":(788,240,1080,590),"annoyed":(0,685,325,1040),"surprised":(740,668,1086,1050)},
 "relative": {"smile":(8,190,320,473),"curious":(754,180,1080,474),"neutral":(0,551,307,851),"surprised":(752,552,1080,851)},
 "host": {"smile":(700,120,1072,396),"neutral":(750,410,1075,698),"annoyed":(687,715,1086,1020),"surprised":(684,1040,1086,1404)},
}
POLYGONS = {
 ("boss","neutral"):[(0,210),(256,210),(256,432),(246,451),(255,538),(0,538)],
 ("boss","smile"):[(779,209),(1086,209),(1086,545),(800,545),(805,510),(859,470),(844,433),(779,405)],
 ("relative","smile"):[(0,180),(320,180),(320,298),(294,335),(294,410),(312,448),(280,473),(0,473)],
 ("relative","neutral"):[(0,550),(307,550),(307,702),(285,750),(304,795),(267,851),(0,851)],
 ("relative","curious"):[(754,180),(1086,180),(1086,474),(754,474),(772,432),(751,395)],
}
def extract(im, box, polygon=None):
    if im.mode != "RGBA": raise ValueError("Expected RGBA character sheet")
    out=im.crop(box)
    if polygon:
        mask=Image.new("L",out.size)
        ImageDraw.Draw(mask).polygon([(x-box[0],y-box[1]) for x,y in polygon],fill=255)
        out.putalpha(ImageChops.multiply(out.getchannel("A"),mask))
    alpha=np.asarray(out.getchannel("A"))
    labels,n=label(alpha>80)
    if not n: raise ValueError("Empty portrait")
    counts=np.bincount(labels.ravel()); counts[0]=0
    keep=binary_dilation(labels==counts.argmax(),iterations=2)
    out.putalpha(Image.fromarray(np.where(keep,alpha,0).astype("uint8")))
    bounds=out.getchannel("A").getbbox()
    if not bounds: raise ValueError("Empty portrait")
    out=out.crop(bounds)
    # Keep the aspect ratio, baseline and transparent margins consistent.
    out.thumbnail((352,352),Image.Resampling.LANCZOS)
    canvas=Image.new("RGBA",(384,384))
    canvas.alpha_composite(out,((384-out.width)//2,368-out.height))
    return canvas

def verify_sources():
    manifest=json.loads((SOURCE/"manifest.json").read_text())
    for item in manifest["assets"]:
        p=SOURCE/item["path"]
        raw=p.read_bytes()
        if len(raw)!=item["size"] or hashlib.sha256(raw).hexdigest()!=item["sha256"]:
            raise ValueError("Source hash mismatch: "+str(p))
        with Image.open(p) as im:
            if im.size!=(item["width"],item["height"]): raise ValueError("Source size mismatch")
            if item["alpha"] and im.mode!="RGBA": raise ValueError("Source alpha missing")

def main(output=OUTPUT):
    verify_sources()
    records=[]
    for actor,rects in RECTS.items():
        with Image.open(SOURCE/"characters"/actor/"concept-sheet.png") as im:
            for expr,box in rects.items():
                dst=output/"characters"/actor/(expr+".png")
                dst.parent.mkdir(parents=True,exist_ok=True)
                extract(im,box,POLYGONS.get((actor,expr))).save(dst,optimize=True)
                records.append({"path":dst.relative_to(output).as_posix(),"actor":actor,"expression":expr,"size":[384,384],"anchor":[0.5,0.0],"sha256":hashlib.sha256(dst.read_bytes()).hexdigest()})
    dst=output/"scenes/office.png"
    dst.parent.mkdir(parents=True,exist_ok=True)
    with Image.open(SOURCE/"scenes/office.png") as im:
        # Match the prototype's 16:9 background; no distortion.
        im=im.convert("RGB")
        im.thumbnail((960,540),Image.Resampling.LANCZOS)
        im.save(dst,optimize=True)
    with Image.open(dst) as im:
        records.append({"path":"scenes/office.png","size":list(im.size),"sha256":hashlib.sha256(dst.read_bytes()).hexdigest()})
    (output/"runtime-manifest.json").write_text(json.dumps({"version":"0.3","assets":records,"missingExpressionFallback":"neutral, then SVG"},indent=2)+"\n")
    print(f"Prepared {len(records)} original-art textures")
    return records
if __name__=="__main__":main()
