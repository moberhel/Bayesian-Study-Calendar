"""Student scenarios and one-day snapshots used by the demo and the tests."""
from __future__ import annotations
import datetime as dt
from .simulation import Student

TODAY = dt.date.today()
EXAM = TODAY + dt.timedelta(days=8)


def make_students() -> dict[str, Student]:
    """Fresh (mutable) Student objects, one per scenario."""
    return {
        "STRUGGLING": Student("struggling", {"Bayes nets": "Hard", "Inference": "Hard", "Utility": "Hard"}, 0.10, 1.0),
        "ADVANCED": Student("advanced", {"Bayes nets": "Easy", "Inference": "Easy", "Utility": "Easy"}, 0.80, 0.5),
        "MIXED (one hard concept)": Student("mixed", {"Bayes nets": "Easy", "Inference": "Hard", "Utility": "Easy"}, 0.45, 1.5),
        "ANXIOUS ADVANCED": Student("anxious", {"Bayes nets": "Easy", "Inference": "Easy", "Utility": "Hard"}, 0.65, 3.5),
    }


SNAPSHOTS = {
    "Struggling student, 2 days to exam":
        dict(Diff1="Hard", Diff2="Hard", Diff3="Hard", Quiz="Poor", DaysLeft="Few", Stress="Low"),
    "Struggling student, 8 days to exam":
        dict(Diff1="Hard", Diff2="Hard", Diff3="Hard", Quiz="Poor", DaysLeft="Many", Stress="Low"),
    "Advanced student, 8 days to exam":
        dict(Diff1="Easy", Diff2="Easy", Diff3="Easy", Quiz="Good", DaysLeft="Many", Stress="Low"),
    "Advanced but burnt out, 4 days to exam":
        dict(Diff1="Easy", Diff2="Easy", Diff3="Easy", Quiz="Good", DaysLeft="Some", Stress="High"),
}
