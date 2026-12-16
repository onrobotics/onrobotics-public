import numpy as np

from robot_constants import JOINT_MIN, JOINT_MAX, TOP_DOWN_ROTATION

# returns an error message, or None if all 7 joints are inside their limits
def check_joint_limits(joints):
    name = "gripper"
    for i in range(7):
        if joints[i] < JOINT_MIN[i] or joints[i] > JOINT_MAX[i]:
            if i == 6:
                return f"{name} outside limit (0.0 to 1.0), got {joints[i]}"
            return f"joint {i} outside limit ({JOINT_MIN[i]} to {JOINT_MAX[i]}), got {joints[i]}"
    return None

# lowest grasp_site height along the path from start to end, checked at 21 points
def lowest_gripper_z(solver, start, end, steps=20):
    start = np.array(start)
    end = np.array(end)
    
    min_z = np.inf

    for k in range(steps+1): # +1 so start & end pose get checked
        t = k / steps
        blend = start + t*(end-start) # linear step progression 
        blend_i2rt = np.concatenate([blend[:6],[0.0, 0.0]])
        pose = solver.fk(blend_i2rt)
        if pose[2,3] < min_z:
            min_z = pose[2,3]
    return min_z

# i <3 linear alg!
# if this is confusing:
# https://www.youtube.com/playlist?list=PLggLP4f-rq02vX0OQQ5vrCxbJrzamYDfx (chp 3)
# and/or
# https://hades.mech.northwestern.edu/index.php/Modern_Robotics (chp 4 & 6)
def solve_pose(arm, solver, x, y, z):
    # forward is you give six joint angles and get a pose (4x4 matrix which contains orientation + xyz)
    # backwards is you give a pose and get six joint angles

    # new pose that we want to move to
    pose = np.eye(4)
    pose[:3, :3] = TOP_DOWN_ROTATION
    pose[:3, 3] = [x,y,z]
    
    # current arm joints and then converted to to fit i2rt kinematics
    armpos = arm.get_joints()
    # i2rt uses 8 seed values
    # important to note that we get set the two gripper values to 0 regardless of what they were
    # if we do eventually need to target something that does matter on finger position these 
    # last two values might change
    armpos_i2rt = np.concatenate([armpos[:6],[0.0, 0.0]])
    

    # converts initial joint data (armpos_i2rt) into new joint values (new_joints) using final pose (pose)
    # that update_over_time() can read and move robot arm with
    success, new_joints = solver.ik(pose, "grasp_site", init_q=armpos_i2rt, verbose=True)

    # get pose of new joint angles and check with the orignal xyz coords
    check = solver.fk(new_joints)
    error = np.linalg.norm(check[:3, 3] - np.array([x, y, z]))


    # make sure forward and backward aren't off by too much
    if error >  0.002:
        print(f"Unreachable: gripper would be {error*1000:.1f} mm off target")
        return None
    if not success:
        print(f"IK hit iteration cap but is within tolerance: {error*1000:.2f} mm off")

    new_joints = np.append(new_joints[:6], armpos[6])
    return new_joints