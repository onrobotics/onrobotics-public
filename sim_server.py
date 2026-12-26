import numpy as np
import sys, pathlib, os
import threading
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "vendor"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from i2rt.robots.utils import ArmType, GripperType, combine_arm_and_gripper_xml
from i2rt.robots.kinematics import Kinematics
from robot_constants import SCAN_JOINTS, JOINT_SPEED, MIN_DURATION, GRASP_Z, FLOOR_TOLERANCE, PICK_X_MIN, PICK_X_MAX, PICK_Y_MIN, PICK_Y_MAX
from arm_checks import check_joint_limits, lowest_gripper_z, solve_pose

#  cd ~/Desktop/Python/ONRobotics/client && ~/Desktop/Python/simenv/bin/uvicorn sim_server:app --port 8001

# i2rt writes a temp file to /tmp, which Windows doesn't have (becomes C:\tmp there)
os.makedirs("/tmp", exist_ok=True)
model_path = combine_arm_and_gripper_xml(ArmType.YAM, GripperType.LINEAR_4310)
i2rt_solver = Kinematics(model_path, "grasp_site")

class SimArm:
    def __init__(self):
        # runs once, when the object is created
        self.joints = SCAN_JOINTS.copy()

    def get_joints(self):
        return np.array(self.joints)

    # duration is ignored bc we're on sim (no time needed)
    def update_over_time(self, target, duration):
        self.joints = np.array(target, dtype=float)

# body for POST /joints: exactly 7 joint values
class JointCommand(BaseModel):
    joints: list[float] = Field(min_length=7, max_length=7)

left_arm = SimArm()

class Position(BaseModel):
    x: float = Field(ge=PICK_X_MIN, le=PICK_X_MAX)
    y: float = Field(ge=PICK_Y_MIN, le=PICK_Y_MAX)
    z: float = Field(ge=GRASP_Z, le=0.30)


app = FastAPI()
lock = threading.Lock()

@app.get("/joints")
def read_joints():
    current = left_arm.get_joints().tolist()
    return {"joints": current}

@app.post("/joints")
def write_joint(command: JointCommand):
    got_lock = lock.acquire(blocking=False)
    if got_lock is False: # if this statement is true raise will exit the function
        raise HTTPException(status_code=409, detail="arm busy")
    try:
        result = check_joint_limits(command.joints)
        if result is not None:
            raise HTTPException(422, detail=result)
        current = left_arm.get_joints()
        lowest = lowest_gripper_z(i2rt_solver, current, command.joints)
        if lowest < GRASP_Z - FLOOR_TOLERANCE:
            raise HTTPException(422, detail=f"gripper would reach z = {lowest:.3f} m, below the {GRASP_Z} m floor")
        delta = max(abs(command.joints[i] - current[i]) for i in range(7))
        duration = max(MIN_DURATION, delta / JOINT_SPEED)
        left_arm.update_over_time(np.array(command.joints), duration)
        time.sleep(duration + 1)
        return {"success": True, "duration": duration}
    finally:
        lock.release()

@app.post("/solve")
def solve(position: Position):
    got_lock = lock.acquire(blocking=False)
    if got_lock is False: # if this statement is true raise will exit the function
        raise HTTPException(status_code=409, detail="arm busy")
    try:
        joints = solve_pose(left_arm,i2rt_solver,position.x,position.y,position.z)
        if joints is None:
            raise HTTPException(422, detail="position unreachable")
        return {"joints": joints.tolist()}
    finally:
        lock.release()