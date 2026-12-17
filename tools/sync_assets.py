"""Export original SVG sources into Cocos resources; run from any cwd."""
from pathlib import Path
import json
from prepare_original_art import main as prepare_original
import cairosvg
from prepare_v07_art import main as prepare_v07
ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "client/cocos/assets/resources"
def main():
    manifest = json.loads((ROOT / "assets/manifest.json").read_text())
    for item in manifest["assets"]:
        if item["type"] == "concept":
            continue
        src = ROOT / "assets" / item["path"]
        dst = RES / "art" / Path(item["path"]).with_suffix(".png")
        dst.parent.mkdir(parents=True, exist_ok=True)
        cairosvg.svg2png(url=str(src), write_to=str(dst))
    prepare_original()
    prepare_v07()
    payload = {key: json.loads((ROOT / "content" / (key + ".json")).read_text()) for key in ("scenarios", "npcs")}
    (RES / "content.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print("Exported", sum(i["type"] != "concept" for i in manifest["assets"]), "runtime textures")
if __name__ == "__main__":
    main()
