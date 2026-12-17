import requests

# cd ~/Desktop/Python/ONRobotics/client && python3

class ArmError(Exception):
    pass

_state = {"url": "", "camera_url": ""}

# allows students to connect to http
def connect(target):

    _state["url"] = f"http://{target}:8001"

def connect_camera(target):
    _state["camera_url"] = f"http://{target}:8000"

def get_frame():
    # both imports are here instead of on top bc students won't need them
    # until they start working with camera detection (week 7)
    import cv2
    import numpy as np
    camera_url = _state["camera_url"]
    if not camera_url:
        raise ArmError("call connect_camera() first")
    r = requests.get(camera_url + "/frame", timeout=5)
    if r.status_code != 200:
        raise ArmError(f"camera error: {r.status_code}")
    frame = np.frombuffer(r.content, dtype = np.uint8)
    frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)
    if frame is None:
        raise ArmError("camera sent something that isn't an image")
    return frame

def solve(x, y, z):
    url = _state["url"]
    if not url: # true for an empty string and false for a non-empty one
        raise ArmError("call connect() first")
    r = requests.post(url + "/solve", json={"x": x, "y": y, "z": z}, timeout=10)
    if r.status_code == 409:
        raise ArmError(f"arm is busy, someone else is using it: {r.status_code}")
    if r.status_code == 422:
        detail=r.json()["detail"]
        if isinstance(detail,list):
            raise ArmError(detail[0]["msg"])
        raise ArmError(detail)
    if r.status_code != 200:
        raise ArmError(f"something unexpected happened: {r.status_code}")
    return r.json()["joints"]

def get_joints():
    url = _state["url"]
    if not url: # true for an empty string and false for a non-empty one
        raise ArmError("call connect() first")
    r = requests.get(url + "/joints", timeout=5)
    if r.status_code == 503:
        detail=r.json()["detail"]
        raise ArmError(detail)
    if r.status_code != 200:
        raise ArmError(f"arm error: {r.status_code}")
    return r.json()["joints"]

def set_joints(joints):
    url = _state["url"]
    if not url: # true for an empty string and false for a non-empty one
        raise ArmError("call connect() first")
    r = requests.post(url + "/joints", json={"joints": joints}, timeout=60)
    if r.status_code == 409:
        raise ArmError(f"arm is busy, someone else is using it: {r.status_code}")
    if r.status_code == 422:
        detail=r.json()["detail"]
        if isinstance(detail,list):
            raise ArmError(detail[0]["msg"])
        raise ArmError(detail)
    if r.status_code == 503:
        detail=r.json()["detail"]
        raise ArmError(detail)
    if r.status_code != 200:
        raise ArmError(f"something unexpected happened: {r.status_code}")

def set_gripper(grip_val):
    current = get_joints()
    current[6] = grip_val
    set_joints(current)
