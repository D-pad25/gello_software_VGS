import datetime
import pickle
from pathlib import Path
from typing import Dict

import numpy as np


def save_frame(
    folder: Path,
    timestamp: datetime.datetime,
    obs: Dict[str, np.ndarray],
    action_joint: np.ndarray,
    action_ee: np.ndarray,
    delta_action_ee: np.ndarray,
    windows_format: bool = False
) -> None:
    # obs["control"] = action  # add action to obs
    obs["control_joint"] = action_joint  # add action to obs
    obs["control_ee"] = action_ee  # add action to obs
    obs["delta_control_ee"] = delta_action_ee  # add action to obs
    # make folder if it doesn't exist
    folder.mkdir(exist_ok=True, parents=True)

    if windows_format:
        timestamp = timestamp.strftime("%Y-%m-%dT%H-%M-%S.%f")
    else:
        timestamp = timestamp.isoformat()
    recorded_file = folder / (timestamp + ".pkl")

    with open(recorded_file, "wb") as f:
        pickle.dump(obs, f)
