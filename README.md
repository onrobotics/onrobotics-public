# ON Robotics: student files

These are the files you need for the ON Robotics course: the Python library you use to control the robot arm, and a simulator of the arm that runs on your own computer.

| File | What it is |
|---|---|
| `arm.py` | The library you use to control the arm and read the camera |
| `sim_server.py` | The simulator. It behaves like the real arm, with the same commands and safety checks. |
| `requirements.txt` | The Python packages the course needs |
| `arm_checks.py`, `robot_constants.py` | The safety checks and the arm's measurements |
| `vendor/` | A copy of the i2rt library, which the simulator uses to calculate the arm's position |
| `examples/` | Images from ON Robotics' remote lab: the week 6 example images, and the labeled dataset for week 7 |

Don't change these files. Save your own programs in this folder, so Python can find `arm.py`.

## Getting started

Week 2 of the course explains each step. In short, on Windows:

1. Install Python 3.13 from python.org.
2. Click the green **Code** button on this page, then **Download ZIP**, and extract it.
3. Open PowerShell in the extracted folder and run:

```
py -3.13 -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -m uvicorn sim_server:app --port 8001
```

4. Leave that window open. In a second PowerShell window in the same folder, start Python with `venv\Scripts\python` and run:

```
import arm
arm.connect("127.0.0.1")
arm.get_joints()
```

On a Mac, use `python3.13` instead of `py -3.13`, and `venv/bin/python` instead of `venv\Scripts\python`.

## License

The i2rt library in `vendor/i2rt` is MIT licensed by I2RT Robotics. See `vendor/i2rt/LICENSE`.
