import sys
import hashlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from prepare_original_art import main, RECTS
def test_original_art(tmp_path):
    records=main(tmp_path)
    assert len(records)==21
    assert sum(len(v) for v in RECTS.values())==20
    for item in records:
        p=tmp_path/item["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==item["sha256"]
        with Image.open(p) as im:
            assert list(im.size)==item["size"]
            if "actor" in item:
                assert im.mode=="RGBA" and im.size==(384,384)
                assert im.getpixel((0,0))[3]==0
                assert im.getchannel("A").getbbox() is not None
    second=main(tmp_path/"repeat")
    assert second==records
