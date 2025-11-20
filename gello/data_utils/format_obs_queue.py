import threading
from queue import Queue, Empty
import pickle
from pathlib import Path
import datetime
import numpy as np
from typing import Dict




class AsyncSaver:
    def __init__(self, windows_format: bool = True):
        self.queue = Queue(maxsize=100)
        self.running = True
        self.windows_format = windows_format
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def save(
        self, 
        folder: Path, 
        timestamp: datetime.datetime, 
        obs: Dict[str, np.ndarray], 
        action_joint: np.ndarray,
        action_ee: np.ndarray,
        delta_action_ee: np.ndarray,
        # action: np.ndarray,
        label: str):

        # Queue a tuple for saving
        self.queue.put((folder, timestamp, obs.copy(), action_joint.copy(), action_ee.copy(),delta_action_ee.copy(), label))

    def _run(self):
        while self.running or not self.queue.empty():
            try:
                folder, timestamp, obs, action_joint, action_ee, delta_action_ee, label = self.queue.get(timeout=0.1)

                # Add label suffix if provided
                if label is not None:
                    folder = folder.with_name(folder.name + f"_{label}")

                folder.mkdir(parents=True, exist_ok=True)
                if self.windows_format:
                    filename = timestamp.strftime("%Y-%m-%dT%H-%M-%S.%f")
                else:
                    filename = timestamp.isoformat()

                
                
                obs["control_joint"] = action_joint
                obs["control_ee"] = action_ee
                obs["delta_control_ee"] = delta_action_ee
                file_path = folder / f"{filename}.pkl"
                with open(file_path, "wb") as f:
                    pickle.dump(obs, f)

            except Empty:
                continue
            except Exception as e:
                print(f"[AsyncSaver Error] {e}")

    def stop(self):
        self.running = False
        self.thread.join()
