import pytest
from aivideo.models import Scene
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson


@pytest.mark.parametrize("spoken,template,key,expected",[
    ("Read the list [3, 6, 9].","array","values",["3","6","9"]),
    ("Draw a 4-column grid.","grid","cols",4),
    ("Trace the cycle: evaporation → condensation → rain.","cycle","items",["evaporation","condensation","rain"]),
])
def test_narration_supplies_template_fields(spoken,template,key,expected):
    scene=Scene("teaching","Worked example",narration=spoken,teaching_role="explain")
    beats=pack_lesson(scene,desktop_steps(scene))["scenes"]
    assert beats[0]["tpl"]==template
    assert beats[0]["data"][key]==expected
    assert beats[0]["data"]["say"]==spoken
