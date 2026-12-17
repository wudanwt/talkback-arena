"""Build game-ready static cutouts and vector backgrounds from V0.7 source art."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import label,binary_dilation
import cairosvg
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"assets/v07"
OUTPUT=ROOT/"client/cocos/assets/resources/art_v2"
# Row-major source cell ordering, verified against actual illustration.
CAST=["player_b","sarcastic","moralist","arguer","director","credit","borrower","player_alt"]
def verify():
    manifest=json.loads((SOURCE/"source-manifest.json").read_text())
    for item in manifest["assets"]:
        path=SOURCE/item["path"];data=path.read_bytes()
        if len(data)!=item["size"] or hashlib.sha256(data).hexdigest()!=item["sha256"]:raise ValueError("source hash mismatch")
        with Image.open(path) as im:
            if im.size!=(item["width"],item["height"]):raise ValueError("source dimensions")
            if item["alpha"] and im.mode!="RGBA":raise ValueError("source alpha")
def cutout(image,index):
    x=index%4*384;y=index//4*512
    tile=image.crop((x,y,x+384,y+512))
    a=np.asarray(tile.getchannel("A"))
    labs,n=label(a>120)
    if n<1:raise ValueError("empty sprite")
    counts=np.bincount(labs.ravel());counts[0]=0
    keep=binary_dilation(labs==counts.argmax(),iterations=2)
    tile.putalpha(Image.fromarray(np.where(keep,a,0).astype("uint8")))
    bounds=tile.getchannel("A").getbbox()
    if not bounds:raise ValueError("empty alpha")
    tile=tile.crop(bounds)
    tile.thumbnail((352,472),Image.Resampling.LANCZOS)
    out=Image.new("RGBA",(384,512))
    out.alpha_composite(tile,((384-tile.width)//2,496-tile.height))
    return out
def main(output=OUTPUT):
    verify()
    entries=[]
    def record(dst,kind,extra=None):
        with Image.open(dst) as im:
            entries.append({"path":dst.relative_to(output).as_posix(),"kind":kind,"size":list(im.size),"sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),**(extra or {})})
    with Image.open(SOURCE/"characters/cast-sheet.png") as im:
        for i,actor in enumerate(CAST):
            dst=output/"characters"/actor/"pose.png";dst.parent.mkdir(parents=True,exist_ok=True)
            cutout(im,i).save(dst,optimize=True)
            record(dst,"static-full-body",{"actor":actor,"expression":None,"anchor":[0.5,0]})
    for name in ("home","cafe"):
        dst=output/"scenes"/(name+".png");dst.parent.mkdir(parents=True,exist_ok=True)
        cairosvg.svg2png(url=str(SOURCE/"scenes"/(name+".svg")),write_to=str(dst),output_width=960,output_height=540)
        record(dst,"vector-background")
    for src in sorted((SOURCE/"ui").glob("*.svg")):
        dst=output/"ui"/(src.stem+".png");dst.parent.mkdir(parents=True,exist_ok=True)
        cairosvg.svg2png(url=str(src),write_to=str(dst),output_width=128,output_height=128)
        record(dst,"vector-icon")
    (output/"v07-runtime-manifest.json").write_text(json.dumps({"version":"0.7","assets":entries},indent=2)+"\n")
    print("V0.7 runtime textures:",len(entries))
    return entries
if __name__=="__main__":main()
