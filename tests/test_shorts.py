import json
import shutil
import subprocess
from pathlib import Path

import pytest
from short_factory.render import load_spec, render, _wrap


def sample(tmp_path):
    p = tmp_path / 'input.json'
    p.write_text(json.dumps({'format':'logic_quest','title':'Puzzle','question':'A+B=9 and A-B=3. Find A.','answer':'6','rights_confirmed':True,'durations':{'hook':0.3,'question':0.3,'reveal':0.3,'cta':0.3}}))
    return p


def test_contract(tmp_path):
    spec = load_spec(sample(tmp_path))
    assert spec['durations']['question'] == 0.3


def test_reject_unlicensed(tmp_path):
    p = sample(tmp_path)
    x = json.loads(p.read_text()); x['rights_confirmed'] = False
    p.write_text(json.dumps(x))
    with pytest.raises(ValueError, match='rights'):
        load_spec(p)


def test_reject_invalid(tmp_path):
    p = sample(tmp_path)
    x = json.loads(p.read_text()); x['format'] = 'unknown'
    p.write_text(json.dumps(x))
    with pytest.raises(ValueError, match='Unknown format'):
        load_spec(p)


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='ffmpeg absent')
def test_render_vertical_video(tmp_path):
    target = tmp_path / 'video.mp4'
    report = render(load_spec(sample(tmp_path)), target, width=160, height=288, fps=5)
    assert target.is_file() and target.stat().st_size > 1000
    assert report['status'] == 'draft_review_required'
    duration = subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(target)], text=True)
    assert 1.0 <= float(duration) <= 1.8
