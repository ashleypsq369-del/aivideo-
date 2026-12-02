from aivideo.models import Scene, ScenePlan
from aivideo.teacher.profiles import apply_teacher, profile_for
from aivideo.teacher.review import review_lesson


def test_pilot_teachers_change_delivery_without_rewriting_source_claims():
    claim = "Sunlight warms surface water."
    def plan():
        return ScenePlan("Water", [Scene("title", "Water", narration="How does water warm?"),
                                  Scene("bullets", "Sunlight", narration=claim)])
    guide, challenge = plan(), plan()
    apply_teacher(guide, profile_for("guide"), rewrite_opening=True)
    apply_teacher(challenge, profile_for("challenger"), rewrite_opening=True)
    assert guide.scenes[0].narration != challenge.scenes[0].narration
    assert guide.scenes[1].narration == challenge.scenes[1].narration == claim
    assert profile_for("guide").speed < profile_for("challenger").speed


def test_teacher_delivery_is_blocked_by_quality_or_missing_checks():
    plan = ScenePlan("Water", [Scene("title", "Water", narration="How does water warm?")])
    for ready in (True, False):
        review = review_lesson(profile_for("guide"), plan, {"ready": ready}, {})
        assert not review["approved_for_delivery"]
    plan.scenes.append(Scene("quiz", "Check", question="What warms the water?",
                             options=["Sunlight", "Shade"], answer_index=0,
                             takeaway="The source says sunlight warms the water."))
    assert review_lesson(profile_for("guide"), plan, {"ready": True}, {})["approved_for_delivery"]
