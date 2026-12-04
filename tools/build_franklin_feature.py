"""Build the English documentary plan from original narration and archival references."""
import argparse
from hashlib import md5
import json
from pathlib import Path
import re
from urllib.parse import quote


CHAP_ROUTES = [
    ["Greenhithe · May 1845", "Disko Bay · July 1845", "Baffin Bay"],
    ["Greenhithe · 134 aboard", "Disko Bay · 129 continue", "Beechey · first winter"],
    ["Beechey · 1845–46", "Northwest of King William Island", "Icebound · September 1846"],
    ["Ships abandoned · 22 April 1848", "King William Island", "Back's Great Fish River · intended"],
    ["Pelly Bay · 1854", "Ugjulik oral history", "Gjoa Haven"],
    ["Erebus Bay", "Archaeological context", "DNA and genealogy"],
    ["Erebus · found 2014", "Terror · found 2016", "Underwater archaeology"],
    ["Beechey: graves", "Victory Point: record", "Erebus and Terror: wreck sites"],
]

FACTS = [
    "https://parks.canada.ca/lhn-nhs/nu/epaveswrecks/culture/histoire-history/qui-who",
    "https://parks.canada.ca/lhn-nhs/nu/epaveswrecks/culture/inuit/qaujimajatuqangit",
    "https://doi.org/10.1371/journal.pone.0202983",
    "https://www.sciencedirect.com/science/article/pii/S2352409X24003766",
    "https://www.sciencedirect.com/science/article/pii/S2352409X26001744",
    "https://doi.org/10.1017/S003224742610031X",
    "https://www.canada.ca/en/parks-canada/news/2024/08/parks-canada-and-kitikmeot-inuit-celebrate-the-10th-anniversary-of-locating-the-wreck-of-hms-erebus.html",
]


def build(project):
    plan = json.loads((project / "opening.json").read_text(encoding="utf-8"))
    archive = json.loads((project / "feature-assets.json").read_text(encoding="utf-8"))
    script = (project / "feature-script.txt").read_text(encoding="utf-8").strip()
    plan["facts"].extend(FACTS)
    plan["chapters"] = [{"title": "The last message", "first_scene": plan["scenes"][0]["id"]}]
    for index, chunk in enumerate(re.split(r"(?m)^# ", script)[1:]):
        title, *passages = re.split(r"(?m)^@", chunk)
        chapter_id = f"chapter-{index+1:02d}"
        plan["chapters"].append({"title": title.strip(), "first_scene": f"{chapter_id}-01"})
        for seq, passage in enumerate(passages, 1):
            asset, narration = passage.strip().split("\n", 1)
            scene = {"id": f"{chapter_id}-{seq:02d}", "narration": " ".join(narration.split()),
                     "chapter": title.strip()}
            if asset == "route" or (index == 6 and seq in (2, 3, 5)):
                scene.update(label="Original evidence diagram · not to scale",
                             diagram=CHAP_ROUTES[index],
                             highlight=(seq - 1) % len(CHAP_ROUTES[index]),
                             source=plan["facts"][0], rights="Original graphic")
            else:
                filename, label = archive[asset]
                site_name = filename.replace(" ", "_")
                digest = md5(site_name.encode("utf-8")).hexdigest()
                scene.update(label=label, source=f"https://commons.wikimedia.org/wiki/File:{quote(site_name)}",
                             image=f"https://upload.wikimedia.org/wikipedia/commons/{digest[0]}/{digest[:2]}/{quote(site_name)}",
                             rights="Public domain historical work, archive image framed for video",
                             detail=asset == "record-detail")
            plan["scenes"].append(scene)
    words = sum(len(scene["narration"].split()) for scene in plan["scenes"])
    if words < 5300 or len(plan["chapters"]) != 9:
        raise RuntimeError(f"Incomplete Franklin script: {words} words")
    print(f"Production plan: {words} words, {len(plan['scenes'])} scenes, {len(plan['chapters'])} chapters")
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.write_text(json.dumps(build(args.project), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
