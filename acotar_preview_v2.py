"""Draft-only ACOTAR full-part preview using existing art, no image API."""
import sys
import shutil
from pathlib import Path
import generate_video as g

# First eight scenes match the pilot. Later images are atmosphere only.
MAP = [1,2,3,4,5,6,7,8,8,8,8,8,8,8,8,8,8,8,8,8,2,8,7,7,1,1,7,8,8,2]

def select(mode, index, query, destination, directory, prompt=None):
    if mode != "manual":
        raise ValueError("Preview requires manual mode")
    n = MAP[index]
    source = directory / f"scene_{n:03}.jpg"
    shutil.copyfile(source, destination)
    return {"provider":"local", "file":source.name,
            "preview_only":True, "semantic_review":"not performed",
            "visual_role":"pilot illustration" if index < 8 else "approximate atmosphere; replacement required"}

def camera(index, frames, width=1920, height=1080, fps=30):
    # Smooth alternating push/pull and drift, no abrupt reset within a scene.
    period = max(1, fps * 12)
    e = f"(1-cos(2*PI*on/{period}))/2"
    z = f"1.06+0.12*({e})"
    x = f"(iw-iw/zoom)*(0.5+0.28*sin(2*PI*on/{period}+{index%4}*PI/2))"
    y = f"(ih-ih/zoom)*(0.5+0.18*cos(2*PI*on/{period}))"
    return f"scale=3840:2160,zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={fps},setsar=1"

if __name__ == "__main__":
    g.select_image = select
    g.camera_filter = camera
    g.main()
