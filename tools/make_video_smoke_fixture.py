"""Generate original synthetic footage and speech for the Actions media test."""
import json
from pathlib import Path
import subprocess
import sys


PARAGRAPHS = [
    "Why did the lighthouse go dark? Imagine arriving at an island where the light that usually guides ships is gone. The door is shut, the tower is empty, and a storm is moving in from the west.",
    "What can a lighthouse log reveal? The keeper writes down the weather and any delay in the daily supply boat. A missing entry draws attention, but a missing entry also has more than one possible cause.",
    "How could the storm change the evidence? Waves can sweep the landing clean and scatter ordinary gear along the shore. Objects may move far from the place where someone last handled them.",
    "Why does the map matter? The shortest path between the tower and the landing crosses an exposed ridge. The sheltered route is longer, but a crew carrying tools might choose it during a storm.",
    "Could a spare lamp explain the timing? The replacement needs fuel and a clear lens. A note that says the lamp was repaired still leaves open the question of when it was lit again.",
    "What if the witness heard a signal from another boat? The sound can travel in fog even when the vessel is out of sight. A report of a bell tells us what was heard, but its source remains uncertain.",
    "How should we weigh these clues? Start with what each source records directly. Then compare details like tide, wind, and travel time. A story needs to fit the independent observations before it earns confidence.",
    "What would change the answer? A second account from the same evening, written before the story spread, might narrow down the time. Until then, the empty lighthouse gives us a question and several plausible explanations.",
]

FOLLOW_UPS = [
    "The first arrival would have only a few minutes to observe the island before the water rose. Think about the scene from that person's point of view. There is a route back to the boat, a steep set of stairs to the tower, and very little daylight. Which detail would a careful observer write down first, and which details would only become visible the next morning?",
    "A useful log contains times, observations, and names. The keeper might be busy during rough weather or forget to transfer a note from a pocket book. Another version of the same entry could survive among the supplies. Reading several days of entries would give us a baseline. We could then compare the records on the evening in question with the way ordinary shifts were logged earlier.",
    "Sketch a line along the rocks and mark the height reached by the waves. The approach runs between two outcrops where the current changes direction. A light float and a heavy box would behave differently there. Before treating a stranded object as a clue to anyone's movements, we would need to explain how the water might have carried it and why it stopped at that point.",
    "People who have walked the ridge know there are places where wind makes even an easy load awkward. The sheltered path has its own hazard, a step slick with spray near a low wall. We can put a plausible range on each walking time and use it to eliminate an impossible route. The drawing alone cannot tell us which route the keepers preferred after sunset.",
    "There are several stages in bringing a lamp back to service. Someone must clear the old fuel, check the fittings, and test the flame. If the record describes only the delivery of a part, that is one point in a longer process. The boat crew might know more about the delivery time, while a vessel offshore would be better placed to record the first visible light.",
    "Imagine trying to judge distance by ear while the boat moves in a swell. A second signal would help, especially if it came from a fixed point with a known interval. We can compare the ship's notes with reports from shore, taking into account the different positions. A signal consistently heard at both locations would give us a clue with much more weight than one brief sound.",
    "A timeline is easiest to test when every line says who observed it and where. A detail copied by two newspapers still comes from a single witness. A separate tide observation can be useful because it was made for a different purpose. Several small observations pointing in the same direction can narrow the possibilities without telling us what happened in every minute of the night.",
    "One possible source is a letter written by a passenger while still at sea. Another is a repair receipt kept by the harbor office. The most useful find would contain a place and a time which can be compared with the surviving account. The missing pieces show us where to look next. A clear answer depends on finding something that the competing versions cannot all explain.",
]


def main():
    directory = Path(sys.argv[1]).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    scenes = []
    colors = ("navy", "olive", "teal", "maroon", "slateblue", "darkgreen", "purple", "gray")
    for index, (intro, follow_up, color) in enumerate(zip(PARAGRAPHS, FOLLOW_UPS, colors), 1):
        scene_id = f"chapter-{index}"
        picture = directory / f"{scene_id}.mp4"
        audio = directory / f"{scene_id}.wav"
        narration = intro + " " + follow_up
        subprocess.run(["espeak-ng", "-v", "en-us", "-s", "130", "-w", str(audio), narration], check=True)
        subprocess.run([
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=640x360:r=24:d=2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(picture),
        ], check=True)
        scenes.append({"id": scene_id, "footage": picture.name, "audio": audio.name, "narration": narration})

    (directory / "manifest.json").write_text(json.dumps({
        "project_id": "v3-technical-fixture",
        "settings": {"width": 640, "height": 360, "fps": 24},
        "scenes": scenes,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
