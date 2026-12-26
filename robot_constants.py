import numpy as np


# Captured from i2rt Kinematics (grasp_site frame) at READY_JOINTS.
# NOT interchangeable with ArmSolver's frame 
TOP_DOWN_ROTATION = np.array([
    [-0.99946473,  0.01003825,  0.03113665],
    [ 0.01026997,  0.99992068,  0.00729100],
    [-0.03106099,  0.00760687, -0.99948854],
])
# Gripper pointing down, folded over the table. Captured 2026-10.
# Gripper value (index 6) is ~open.
READY_JOINTS = np.array([
    -0.06656748,   # joint 0, base
     1.40020600,   # joint 1, shoulder
     1.26554513,   # joint 2, elbow
    -1.40554665,   # joint 3
    -0.00934615,   # joint 4
    -0.05626764,   # joint 5
     0.99867822,   # gripper
])

# arm swung ~90deg to -y, clear of the x 0.20-0.44 rectangle so the camera sees the table
SCAN_JOINTS = np.array([
    -1.53944457, 0.00286107, 0.01239796, -0.07763027,
    0.00209812, -0.02880140, 0.99970621,
])

# max and min joint values
JOINT_MIN = [-2.61799, 0.0, 0.0, -1.69297, -1.5708, -2.0944, 0.0]
JOINT_MAX = [3.14159, 3.66519, 3.14159, 1.5708, 1.5708, 2.0944, 1.0]

# makes it so arm speed is based on rad traveled
JOINT_SPEED = 0.5
MIN_DURATION = 0.5

# validated pick rectangle, see workspace_map.py
PICK_X_MIN = 0.20
PICK_X_MAX = 0.44
PICK_Y_MIN = -0.20
PICK_Y_MAX = 0.20

GRIPPER_OPEN = 1.0
GRIPPER_CLOSED = 0.0
TRACKING_ERROR_RAD = 0.004 # Measured 2026-10: commanded 10°, arm consistently lands ~0.23° short

# These are lower bounds for: 
GRASP_Z = 0.015       # how low the gripper will go on the z-axis
FLOOR_TOLERANCE = 0.0005 # 0.5 mm, so a position solved for exactly the floor isn't rejected for a rounding error
GRIPPER_GRASP = 0.1    # how much the gripper will close on a scale from 0 (closed) - 1 (open)
RELEASE_Z = 0.02 # the height the arm moves at when it plans on releasing the cube

# Determines if we're gripping an object (compared with error)
GRIP_DETECT_THRESHOLD = 0.002 # unused rn

# Basically just hovers above the specific object, then we use GRASP_Z to move down to the correct z value
HOVER_Z = 0.08 

CAN0 = "209B378745465006" # the can serials don't mean anything until I fix the issue of hopping between arms 
CAN1 = "206D337C594E5018" # the can serials don't mean anything until I fix the issue of hopping between arms 