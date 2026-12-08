from aivideo.action_clock import ActionClock, action_schedule


def test_stops_action_in_pause_and_on_audio_tail():
    steps=[dict(op="type",say="Type it."),dict(op="save",say="Save now.")]
    words=[dict(word=t,start=a,end=b) for t,a,b in
           [("Type",0,.2),("it",.2,.4),("Save",1.2,1.4),("now",1.4,1.7)]]
    cues,source=action_schedule(steps,words,3)
    clock=ActionClock(cues,words)
    assert source=="speech"
    assert clock.sample(.6)==clock.sample(1.1)==[0,400,-1,400]
    assert clock.sample(1.2)==[1,0,2,500]
    assert clock.sample(1.9)==clock.sample(3)==[1,500,-1,500]


def test_deliberate_prediction_pause_keeps_its_timer():
    words=[dict(word="Predict",start=0,end=1),dict(word="Inspect",start=5,end=6)]
    cues,_=action_schedule([dict(op="predict",say="Predict"),dict(op="inspect",say="Inspect")],words,6)
    assert cues[0]["stop"]==5


def test_estimated_schedule_with_no_alignment():
    cues,source=action_schedule([dict(op="board",say="Open file"),dict(op="save",say="Save file")],[],4)
    assert source=="estimated"
    assert ActionClock(cues,[]).sample(3)==[1,1000,-1,2000]
