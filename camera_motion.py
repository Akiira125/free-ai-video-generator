"""Deterministic sub-pixel moves for still illustrations."""


def camera_filter(index, frames, width=1920, height=1080, fps=30, *, travel=0.16):
    if min(frames, width, height, fps) <= 0 or not 0 <= travel <= 0.30:
        raise ValueError("Invalid still camera geometry")
    # Perspective accepts fractional coordinates. Source-corner transforms stay
    # sub-pixel through the interpolator rather than snapping a cropped rectangle.
    t = f"clip(on/{max(1, frames-1)},0,1)"
    e = f"(({t})*({t})*(3-2*({t})))"
    mode = index % 3
    zoom = [f"1.012+{travel}*{e}", f"1.012+{travel}*(1-{e})", f"1.012+{travel}"][mode]
    center = e if mode == 2 else "0.5"
    left = f"W*(1-({zoom}))*({center})"
    top = f"H*(1-({zoom}))/2"
    corners = (f"x0='{left}':y0='{top}':x1='{left}+W*({zoom})':y1='{top}':"
               f"x2='{left}':y2='{top}+H*({zoom})':"
               f"x3='{left}+W*({zoom})':y3='{top}+H*({zoom})'")
    return (f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={width}:{height},setsar=1,format=yuv444p,"
            f"tpad=stop_mode=clone:stop={frames+1},settb=expr=1/{fps},setpts=N,"
            f"fps={fps},trim=end_frame={frames},"
            f"perspective={corners}:sense=destination:eval=frame:interpolation=cubic")
