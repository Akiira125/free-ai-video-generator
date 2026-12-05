import pytest
from shared_content.adapter import convert
from short_factory.render import load_spec


def payload():
    return {'source_project':'KDP','kind':'logic_quest','content_id':'LQ-MISSION-001','title':'Logic Quest','question':'A+B=9; A-B=3. Find A.','answer':'6','rights':{'status':'confirmed','owner':'Logic Quest Studio'}}


def test_kdp_to_shorts_roundtrip(tmp_path):
    import json
    spec = convert(payload())
    p = tmp_path / 'draft.json'
    p.write_text(json.dumps(spec))
    assert load_spec(p)['source'] == 'KDP:LQ-MISSION-001'
    assert spec['review_status'] == 'draft_review_required'


def test_no_unverified_rights():
    x = payload(); x['rights']['status'] = 'unknown'
    with pytest.raises(ValueError, match='rights'):
        convert(x)


def test_no_empty_question():
    x = payload(); x['question'] = ''
    with pytest.raises(ValueError, match='question'):
        convert(x)
