import sys,hashlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from prepare_v07_art import main,CAST
def test_v07(tmp_path):
    records=main(tmp_path)
    assert len(records)==20
    assert len(CAST)==8
    for a in records:
        p=tmp_path/a["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==a["sha256"]
        with Image.open(p) as im:
            assert list(im.size)==a["size"]
            if a["kind"]=="static-full-body":
                assert im.mode=="RGBA" and im.size==(384,512)
                assert im.getpixel((0,0))[3]==0 and im.getchannel("A").getbbox()
            elif a["kind"]=="vector-background":
                assert im.size==(960,540)
            else:assert im.size==(128,128)
    assert records==main(tmp_path/"repeat")
