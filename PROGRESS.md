# Progress log

Update this every session. `plan.md` says where the project is going; this file says where it is.

## Next task

**Milestone M1, task 3** in `plan.md`: stale data. The monitor must notice a dead sensor, and recover when it returns. Also decide how to handle NaN readings. Before starting: a short rebuild of `on_parameter_change` (see "Rebuild later"). Day-by-day plan: `docs/tracker.png`, drawn from `docs/tracker.csv` by `scripts/make_tracker.py`.

## Verified state (31 December 2026)

| Item | Evidence |
|---|---|
| Laptop runs **native Ubuntu 24.04.5**, not WSL2 | `systemd-detect-virt` prints `none`; root is ext4 on `nvme0n1p2` |
| GPU has 8 GB VRAM (RTX 5060 series) | `nvidia-smi` |
| ROS 2 Jazzy, colcon, RViz2 and rosbag2 are installed | `ros2` and `colcon` on PATH; `dpkg -l` |
| `/auv/depth` works: `Float32`, 1 publisher, 1 subscriber, 2 Hz | `ros2 topic info` and `hz`, run by the user |
| Monitor warns above 3.0 m | No warning at 3.0; first warning at 3.1 |
| Monitor errors above 4.5 m | Still a warning at 4.5; first error at 4.6 |
| Publisher stops at 5.0 m | 9 consecutive 5.0 m readings, none higher |

The last three were checked by Claude, running both nodes for about 30 s on `ROS_DOMAIN_ID=77`.

## Verified on 1 January 2027

| Item | Evidence |
|---|---|
| M1.1: `/auv/get_depth` (`GetDepth`) works | No data: `success=False`; 0.0 m: `True`; live reading: `True` |
| M1.2: limits can be set at launch | 1.0 / 2.0: warning at 1.1 m, critical at 2.1 m. Defaults still 3.1 and 4.6 m |
| M1.2: bad limits stop the node at launch | 5.0/2.0, 3.0/3.0, -1.0/4.5 and 0.0/4.5 all end in a clear `ValueError` |
| Limits can be changed while running; bad ones are refused | 9.0 and 0.0 refused and the old limit kept; 1.0 / 2.0 accepted and used |

## Known problems

- **NaN is not handled.** Comparisons with NaN are false, so a NaN limit passes the checks and a NaN reading raises no alarm.
- **The monitor is silent if the publisher dies.** It cannot tell "depth is steady" from "sensor is dead". This is M1 task 3.
- `package.xml` and `setup.py` still have `TODO` for description and licence.

## Not installed on this Ubuntu system

Gazebo, `ros_gz`, MAVROS, pymavlink, `depthai-ros`. No Isaac Sim or Stonefish files were found by name; the Isaac Sim install you reported was in WSL.

## Open questions for the user

1. Which of these are physically in hand and working: Pixhawk 6X, OAK-D Lite, depth sensor, thrusters, hull? Not needed for January, but it decides when M9 can start.
2. Is a pool available from February?
3. Which teammate can do the handover check in the last week of January?

Answered on 31 December: deadline is one month at 35 h a week; the Jetson Orin Nano goes on the AUV; the lab PC does heavy simulation; the target is SAUVC, then RoboSub, then defence-relevant missions.

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-31 | Dropped the WSL2 workflow for the laptop | The machine runs native Ubuntu |
| 2026-12-31 | January goal: SAUVC 2027 ready in simulation, as a benchmark. Entering 2027 is not the aim. | Set by the user |
| 2026-12-31 | The simulator is reusable: the team uses it for SAUVC 2028, then it grows to RoboSub, then Army | Set by the user. No skipping phases. |
| 2026-12-31 | Jetson Orin Nano is the companion computer; Pi 5 dropped | Set by the user |
| 2026-12-31 | Proposed: ArduSub SITL plus Gazebo Harmonic, Stonefish as fallback | SAUVC needs cameras. Depends on the week 1 depth test. |
| 2027-01-01 | Equal, negative and zero warning limits are refused | Zero was Claude's choice, for the user to confirm: a warning that is always on gets ignored |
| 2026-12-31 | Proposed: arena has all 2027 props now; the AUV does pinger, flare order and ball pickup in phase A2 | They need hydrophones, underwater communication and a gripper |

## Rebuild later

Code the AI wrote that the user should be able to rebuild alone. 

| Topic | Where | Rebuild task |
|---|---|---|
| Changing parameters while running | `on_parameter_change` and `find_limit_problem` in `depth_monitor.py` | Delete `on_parameter_change`, rewrite it without looking, and pass the 9.0 and 1.0 tests. Explain why `self` is updated only after all checks. |

## Session log

- **2026-12-31**: Reviewed the handoff plan against the machine. Verified thresholds and saturation. Found the shutdown crash. Created `CLAUDE.md`, `plan.md`, this file and the backup script.
- **2026-12-31**: Reworked `plan.md` around a simulated SAUVC mission. Read the 2027 rulebook (2027.6.1). The user then clarified that 2027 is a benchmark and the simulator is a long-term team asset; plan updated.
- **2026-12-31**: M0 done. The user set up Git and GitHub, found and fixed the double shutdown (`8d2569f`), and cleared all flake8 errors (`261530c`). Checked: both nodes exit without a traceback; flake8 reports no problems.
- **2027-01-01**: M1.1 and M1.2 pass. The user wrote the service, launch parameters and startup checks. Claude wrote the runtime change callback at the user's request.

## Hours

| Week | Planned | Actual |
|---|---|---|
| 1: 1 to 7 Jan | 35 | |
| 2: 8 to 14 Jan | 35 | |
| 3: 15 to 21 Jan | 35 | |
| 4: 22 to 28 Jan | 35 | |
