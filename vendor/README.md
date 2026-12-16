# Vendored libraries

## i2rt

`i2rt/` is a trimmed copy of the i2rt library by I2RT Robotics (https://github.com/i2rt-robotics/i2rt, version 1.1.2, MIT License, see `i2rt/LICENSE`). The simulator uses it for forward and inverse kinematics.

Only the parts the simulator loads are kept: the Python package, the YAM arm model (`robot_models/arm/yam/v1`) and the linear 4310 gripper (`robot_models/gripper/linear_4310`). Other arm and gripper models, `flow_base`, examples and docs were left out. If a different arm or gripper model is used, copy its folder from the full library into `i2rt/robot_models/`.

Only `sim_server.py` adds this folder to `sys.path`.
