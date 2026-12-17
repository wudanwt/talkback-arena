import json
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def test_content():
    scenarios=read("content/scenarios.json");npcs=read("content/npcs.json")
    assert len(scenarios)==30 and len({s["id"] for s in scenarios})==30
    assert len(npcs)==10
    assert all(s["npcId"] in {n["id"] for n in npcs} for s in scenarios)
    assert all(s["goals"] and s["facts"] and 1<=s["difficulty"]<=5 for s in scenarios)
    synced=read("client/cocos/assets/resources/content.json")
    assert synced=={"scenarios":scenarios,"npcs":npcs}
def test_art():
    manifest=read("assets/manifest.json")
    assert len(manifest["assets"])==67
    for a in manifest["assets"]:
        root=ET.parse(ROOT/"assets"/a["path"]).getroot()
        assert root.attrib["width"]==str(a["width"])
        assert root.attrib["height"]==str(a["height"])
def test_scene_references():
    scene=read("client/cocos/assets/Main.scene")
    def visit(v):
        if isinstance(v,dict):
            if "__id__" in v:assert 0<=v["__id__"]<len(scene)
            for item in v.values():visit(item)
        elif isinstance(v,list):
            for item in v:visit(item)
    visit(scene)
