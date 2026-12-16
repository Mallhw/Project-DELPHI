"""Shared loading and shuffle helpers for the labelled whistles."""
from pathlib import Path
import numpy as np, pandas as pd

REPO = Path(__file__).resolve().parent.parent
TYPES = ["SW_Luna", "SW_Neo", "SW_Nikita", "SW_Nana", "SW_Yosefa", "SW_Dana", "SW_Shy", "NSW_1", "NSW_2", "NSW_3"]


def whistles():
    w = pd.read_csv(REPO / "data/whistles.csv", parse_dates=["date"])
    w = w.sort_values(["date", "recording", "start_s"]).reset_index(drop=True)
    w["c"] = w.type.map({t: i for i, t in enumerate(TYPES)})
    same = w.recording == w.recording.shift()
    w["gap"] = (w.start_s - w.end_s.shift()).where(same)   # silence since the previous labelled whistle; negative = overlap
    w["bout"] = (~same | (w.gap >= 6)).cumsum()
    return w


def p_value(obs, null):
    """One-sided: share of shuffles at least as large as the real value."""
    null = np.asarray(null)
    return (1 + (null >= obs).sum()) / (1 + len(null))
