# Abdhija AUV: project plan

**Updated:** 31 December 2026. Current state is in `PROGRESS.md`. AI rules are in `CLAUDE.md`. The original handoff plan is kept word for word in `docs/archive/`.

## 1. Goals

1. **Vehicle:** an AUV that senses, detects, decides, navigates, inspects and reports, processing data onboard.
2. **Engineer:** you can design, write, debug and defend the important parts yourself.

When they conflict, use the zones in section 2: speed up the boilerplate, never the logic.

### This month's deliverable (1 to 31 January 2027, 35 h a week, about 140 h)

SAUVC 2027 is the **benchmark**. Entering the event is not the aim. There are two products:

1. **A reusable simulator** with the SAUVC 2027 arena and scoring, which the team can use for 2028 and extend for RoboSub.
2. **An AUV that runs the mission in it by itself**, using only sensors the real vehicle will have.

| Level | What the AUV does in simulation |
|---|---|
| **Minimum** | Qualification run (gate, U-turn, gate), plus the arena gate and surfacing |
| **Target** | Minimum, plus avoid the orange flare and drop the ball in the blue drum |
| **Stretch** | Bump one coloured flare; perception and mission running on the Jetson |

The arena contains every 2027 prop, even those the AUV cannot use yet. This proves the software, not the vehicle; the real one needs M9.

### Roadmap: each phase must be earned

| Phase | Goal | Move on when |
|---|---|---|
| **A1. SAUVC 2027 in simulation** (January) | The deliverable above | M7 passes and a teammate can run the simulator alone |
| **A2. Full SAUVC** | Pinger drum, flare order, ball pickup; real vehicle and pool (M9) | All 4 tasks score in simulation, and the qualification run works in a pool |
| **B. RoboSub** | New arena and tasks on the same simulator core | Set from the current handbook when you start |
| **C. Army and defence** | Area survey, hull and harbour inspection, object detection and reporting | Set from a real user's requirement. A person decides on any response to a detection. |

The team checks the 2028 SAUVC rules when they appear and updates the config. The tasks may well stay similar, but don't assume it: the 2027 rules added a surfacing square and changed the video rules.

### Building the simulator so it can be reused

| Part | Contains | Changes for a new competition? |
|---|---|---|
| **Core** | Vehicle, thrusters, sensors, water, ArduSub link | No |
| **Arena** | Prop models and a layout file: sizes, colours, positions, random ranges | New file and props |
| **Rules** | Referee and a points file: scores, penalties, time limits, aborts | New file; new code only for new kinds of task |
| **Mission** | One behaviour per task, plus the order to run them | New behaviours, reuse the old ones |

Two rules keep this from becoming overbuilt:

- **Numbers from a rulebook go in a config file, never in code.** Store the rulebook version beside them.
- **Build only what SAUVC 2027 needs.** Don't guess at RoboSub features; keeping the parts separate is enough.

## 2. How to learn with AI instead of vibe coding

You do not need to memorise syntax. You need to decide what the code should do, recognise when it is wrong, and prove when it is right.

| Zone | Who writes | Examples |
|---|---|---|
| **OWN** | You, from a skeleton with `TODO`s | State machine, failsafes, transforms, sensor maths, debugging |
| **TEMPLATE** | AI drafts; you adapt and explain | Launch files, `setup.py`, node boilerplate |
| **DELEGATE** | AI | Plots, log parsing, formatting |

### The loop for every task

1. **Predict.** Write 3 to 5 lines: inputs, outputs, units, and what should happen on failure.
2. **Attempt.** Fill in the skeleton using the docs. Spend about 30 minutes stuck before asking for the next hint.
3. **Run.** Compare the result with your prediction.
4. **Break it.** Kill a node, send a bad value, unplug something. Was the behaviour safe?
5. **AI review.** Ask "what is wrong with this, and what did I not test?", not "write this".
6. **Explain.** Say aloud what each block does and why. If you can't, it isn't done.
7. **Record.** Commit, and update `PROGRESS.md`.

**Weekly check:** pick one OWN piece and rebuild it from an empty file, with docs but no AI. This is the honest measure of progress.

### Using AI well

- Give evidence: the command, full output, what you expected, and what you ruled out.
- Ask for two or three options with trade-offs, then choose and write down why.
- Ask it to attack your design: "how does this fail underwater?"
- Check its claims against official docs. It can be confidently wrong about versions and parameter names.
- Read every diff before accepting it.

### Debugging

`Reproduce → Observe → Isolate → Hypothesise → Change one thing → Verify → Record the root cause`

## 3. Architecture

```text
Camera → Perception ─┐
                     ├→ Mission state machine → MAVLink bridge → Pixhawk / ArduSub → Thrusters
Depth, IMU, heading ─┘          ↑                                       │
                                └──────────── telemetry ────────────────┘
```

- **Pixhawk / ArduSub:** stabilisation, motor mixing, low-level failsafes. This stays off the companion computer: a Python crash must not stop the vehicle holding itself stable.
- **Companion computer:** camera, perception, mission logic, logging.
- **Stack:** Ubuntu 24.04, ROS 2 Jazzy, Python first; C++17 only where measurements justify it.
- **Not without a written requirement:** Nav2, SLAM, reinforcement learning, Kubernetes, custom neural networks, a second camera framework.

## 4. Simulation

ArduSub SITL (software in the loop) runs the real autopilot firmware on the laptop. SAUVC also needs cameras and an arena, so Gazebo Harmonic joins it.

```text
Gazebo Harmonic (pool, props, cameras, vehicle physics)
      ↕
ArduSub SITL (stabilisation, depth hold) ← MAVLink → your ROS 2 nodes

Referee node: reads true position, keeps score. Your mission never sees its data.
```

| Tool | Decision |
|---|---|
| **ArduSub SITL** | Use from week 1. Works without Gazebo, so mission logic is never blocked. |
| **Gazebo Harmonic** | Use for the arena and cameras |
| **Stonefish** | Fallback if the Gazebo test below fails |
| **Isaac Sim** | Not this month |

### Test this first: does depth reach ArduSub from Gazebo?

The `ardupilot_gazebo` maintainer confirmed in October 2026 that the plugin does not send air-pressure data to SITL, and one user's depth stayed frozen. Another team reports ArduSub, Harmonic, Jazzy and depth hold working on an RTX 5070 Ti, though without measuring accuracy. So test it on your machine in week 1, with a **limit of 8 hours**.

*Pass:* the vehicle dives in Gazebo and ArduSub's reported depth follows it. *Fail:* choose between Stonefish and moving a Gazebo model to match SITL's own simulated position, so Gazebo only supplies images.

### The rule that keeps the simulation honest

Mission code may use only **depth, heading, IMU and camera images**. It must not use true position, or the GPS-like position SITL can provide. GPS does not work underwater and you have no DVL, so a mission that relies on position will pass in simulation and fail in the pool.

### Reuse before building

Check each licence, and record what you borrow.

| Project | Useful for | Note |
|---|---|---|
| [NCTU-AUV/orca](https://github.com/NCTU-AUV/orca) | Qualification and final arenas, referee | Apache-2.0; ROS 2 Humble; docs in Chinese |
| [OpenMantaClaus](https://github.com/kushagra77/OpenMantaClaus) | Labelled SAUVC images, design paper | Apache-2.0; 2nd in 2026, by its own account, with 5 thrusters and one camera |
| [marty-gazebo](https://github.com/Mohit427/marty-gazebo) | Pool world, referee | MIT; Gazebo Fortress and Humble |
| [sauvc-auv](https://github.com/Jasonli891103/sauvc-auv) | Setup notes for your exact stack | No licence shown: read it, don't copy it |

Borrow the arena and data. Write the mission yourself.

## 5. SAUVC rules that shape the design

From the [2027 rulebook](https://sauvc.org/rulebook/), version 2027.6.1. These numbers belong in the arena and rules config files.

| Item | Rule |
|---|---|
| Qualification | Gate 150 cm wide, about 100 cm deep, about 10 m away. Pass, U-turn, pass back. No touching or surfacing. |
| Navigation, **mandatory first** | 150 × 150 cm gate on the pool floor, about 12 m away: 15 points; touching it −2. Touching the **orange flare aborts the attempt**. |
| Drums | 4 on a green 8 × 2 m mat. Blue: 30. Red with 45 kHz pinger: 50. Other red: 10. |
| Reacquire the ball | 60 |
| Coloured flares | 20 each, plus 60 for all 3 in the announced order |
| Surfacing | 5, plus 20 inside the 2 × 2 m square. Surfacing always ends the attempt. |
| Touching floor or wall | −5 each. Automatic abort at 5 touches or 10 s in total. |
| Time bonus | (900 − seconds) × 0.03, after the gate and one other task |
| Vehicle | Within 140 × 100 × 100 cm, up to 52 kg, up to 24 V DC, shrouded propellers, diver-operated kill switch. Under 70 × 50 × 50 cm and under 42 kg earn 10 points each. |

**In the simulator now:** all props, and scoring for every task except ball pickup. **For the AUV in phase A2:** the pinger drum needs hydrophones, flare order needs underwater communication, and ball pickup needs a gripper. The blue drum gives 30 points using only a camera, so start there.

## 6. Milestones

Finish one before starting the next. **Done when** is the acceptance test.

### M0: Clean foundation

1. **Git.** Set your name and email, `git init`, and write a `.gitignore` for `build/`, `install/` and `log/`. Before pushing, exclude `HANDOFF.md` and `docs/archive/chats/`, which contain your chats.
   *Done when* `git status` is clean and you can say why those three folders are ignored.
2. **First debugging task (OWN).** Both nodes crash on Ctrl+C with `rcl_shutdown already called`. Find out who called shutdown first, then fix it.
   *Hint:* read about rclpy's signal handling and compare `rclpy.shutdown()` with `rclpy.try_shutdown()`.
   *Done when* both nodes exit with no traceback, and you can explain the cause.
3. **Style.** Fix the `ament_flake8` errors yourself.
   *Done when* `ament_flake8 src/auv_basics` reports none.

### M1: ROS 2 core

1. **Service (OWN: handler logic).** `depth_monitor` returns the latest depth on request. Start with `std_srvs/srv/Trigger`, then make a custom `.srv` with a numeric field.
   *Done when* `ros2 service call` returns the right depth, and returns `success: false` if no reading has arrived.
2. **Parameters.** Move 3.0 and 4.5 out of the code. Reject a warning limit above the critical limit.
   *Done when* you can change limits at launch without editing Python.
3. **Stale data (OWN).** Raise an error if no reading arrives for a set time.
   *Done when* killing the publisher triggers the error, and restarting it recovers.
4. **Launch file (TEMPLATE)** to start both nodes with one command.
5. **Explain** when to use a topic, a service and an action, with one AUV example of each.

### M2: Tests and replay

1. Move the threshold decision into a plain function and test it with pytest at 3.0, 3.1, 4.5, 4.6, negative and NaN.
2. Record `/auv/depth` with rosbag2 and replay it into the monitor with the publisher off.

*Done when* `colcon test` passes, and you can show a test that fails when you deliberately break the logic.

### M3: Talk to the autopilot (SITL)

1. Run ArduSub SITL and connect QGroundControl.
2. Read heartbeat, depth and heading in a short pymavlink script, so you see the raw protocol.
3. Connect through MAVROS, which has a Jazzy package. Write your own bridge only if MAVROS fails a specific need.
4. Publish SITL depth and heading into ROS. Your M1 monitor should work with little change.

*Done when* ROS depth matches QGroundControl, with sign and units explained, and link loss is detected within a time you chose.

### M4: Mission state machine (the core OWN piece)

The SAUVC qualification run is close to the manual mission you already proved: dive, hold heading, go forward, turn 180 degrees, return.

1. Draw the states, transitions, timeouts and abort paths **before** coding.
2. Run it in SITL without a camera.
3. Inject failures: stale depth, lost link, a timeout in each state.

*Done when* 5 runs in a row complete, and every injected failure ends in a defined safe state.

### M5: SAUVC 2027 arena, cameras and frames

1. Build the arena from a layout file: qualification gate, main gate, orange flare, 4 drums on the mat, 3 coloured flares and the surfacing square, at rulebook sizes.
2. Add front and downward cameras; publish `Image` and `CameraInfo`.
3. Turn a pixel into a bearing by hand (OWN), then check it with TF2.
4. Add a referee that scores from true position, reads points from a rules file, and randomises the layout from a seed. AI can draft the plumbing; **you write the scoring logic and its tests**.

*Done when* the computed gate bearing is within 3 degrees of the true one at five positions, the referee gives the right totals for rulebook examples 1, 4, 7 and 8, and changing a prop's size or points needs no code edit.

### M6: Perception

1. Start with OpenCV colour and shape detection, so you understand what fails and why.
2. Move to YOLO only for the objects where OpenCV fails. Train on the lab PC.
3. Add blue-green tint, blur and haze to the images, and test on **real** SAUVC images too.

*Done when* you have precision, recall and latency per object, with simulated and real images reported separately.

### M7: SAUVC mission (OWN)

Add one behaviour at a time, and keep the previous ones passing:

1. Search for the gate, align and pass.
2. Avoid the orange flare.
3. Find the mat, centre over the blue drum, drop the ball.
4. Surface.
5. *Stretch:* bump one coloured flare.

*Done when* 10 runs with different random layouts give at least 8 gate passes, no orange flare contact and at least 6 blue drum drops. Report every run, including failures. These thresholds are starting proposals.

### Handover check: can the team use it?

Write a README with install, run, "change the arena" and "add a task". Use your setup script.

*Done when* a teammate installs it on another Ubuntu 24.04 machine and completes a scored run without your help. Fix the README wherever they get stuck.

### M8: Jetson in the loop

The laptop runs the simulator; the Jetson runs perception and the mission over Ethernet. Third-party guides say JetPack 7.2 brings Ubuntu 24.04, and so ROS 2 Jazzy, to the Orin Nano. Confirm on NVIDIA's site before flashing, and back up the Jetson first.

*Done when* the M7 mission runs from the Jetson, with FPS, latency, RAM and temperature recorded.

### M9: Real vehicle and pool (after January)

1. Calibrate the camera in air, then **inside the housing underwater**, because refraction changes the optics. Learn `Z = fB/d` and measure stereo depth error.
2. Bench test with **propellers removed**: arming, motor direction, kill switch, link loss.
3. Tethered pool test: leaks, buoyancy, manual control, depth hold, then the mission.
4. Film a qualifying run to the current video rules, for the team's next entry.

*Done when* the qualification run completes 3 times in a row in a real pool, with a recorded bag for each.

## 7. Schedule: 140 hours

| Week | Hours | Work | Gate at the end of the week |
|---|---|---|---|
| 1: 1 to 7 Jan | 35 | M0 (5), M1 (15), M2 (4), Gazebo depth test (8), review (3) | Simulator chosen from evidence |
| 2: 8 to 14 Jan | 35 | M3 (12), M4 (20), review (3) | Qualification run completes in SITL |
| 3: 15 to 21 Jan | 35 | M5 (20), M6 (12), review (3) | Arena scores correctly; gate detected |
| 4: 22 to 28 Jan | 35 | M7 (25), handover check (4), M8 (3), review (3) | Scored runs with random layouts |
| 29 to 31 Jan | spare | Overruns, demo video, write-up | Freeze |

The hours are planning estimates. Log your real hours in `PROGRESS.md`, because they will make the next plan better.

- **If you fall behind, cut in this order:** Jetson, coloured flare, YOLO, blue drum.
- **Do not cut:** M4, failure tests, the honesty rule in section 4, the handover check.
- **If week 2's gate fails,** the month's goal becomes the Minimum level. Decide that on 14 January, not on the 28th.
- Limit research on any one decision to 2 or 3 hours, then experiment.

## 8. Hardware facts

Confirm availability before relying on any of this.

| Item | Status |
|---|---|
| Pixhawk 6X Pro | Planned/current; exact variant unconfirmed |
| Raspberry Pi 5, 8 GB | No longer planned for the vehicle |
| Jetson Orin Nano, 8 GB | **In hand. The companion computer on the AUV.** Not a development machine. |
| OAK-D Lite FF | Selected or considered. IMX214 RGB, 2 × OV7251 stereo at 640 × 480, 75 mm baseline, about 73° × 58° stereo FOV. Not waterproof. |
| Depth sensor | Custom PCB with a Bar02-family component; Bar30 also discussed |
| IMU | BNO085 discussed, in addition to the Pixhawk's own |
| Thrusters | T200 wanted, stock uncertain; fallback about 920 KV custom BLDC. No encoders earlier. |
| Hull | 400 mm sections; 14 holes, penetrators possibly revised to 16. Check the vendor order. |
| Ping360, DVL | Future. Ping360 is a scanning imaging sonar; a DVL measures velocity. |

- **FF or AF:** FF suits a vibrating fixed mount, with RGB focus from about 50 cm to infinity. AF focuses from about 8 cm. This affects only the RGB camera, not stereo.
- **Older prototype, a separate vehicle setup:** Pixhawk 2.4.8, FS-i6/FS-iA6B, 5 motors on MAIN OUT 1 to 5, 3S 5200 mAh battery, 30 A bidirectional ESCs, 930 KV motors.
- **Draft targets, not achieved:** 250 to 300 m depth, about 12 kgf forward and 9 to 9.6 kgf vertical thrust.
- **Earlier ROV, source unconfirmed:** 25 m depth, 8 kgf forward, 4 kgf vertical.
- **TRL:** 4 reported. Don't claim higher without test evidence.
- **Already demonstrated:** a Lua-scripted mission: dive to about 20 cm, hold North, go forward, turn 180 degrees, return, surface. Phase 3 lacked camera and Pi integration.

## 9. Computers

| Machine | Role |
|---|---|
| OMEN laptop, native Ubuntu 24.04 | Daily development, ROS 2, SITL, Gazebo |
| Lab PC: i9-14900KS, RTX 5070 Ti, 64 GB, Windows | YOLO training and heavy simulation. WSL2 proposed, not set up. |
| Jetson Orin Nano | Runs onboard the AUV; M8 and M9 |

Git syncs code, not installed packages, so keep a setup script with the exact install commands. Native Ubuntu also avoids WSL's extra USB and serial setup for the Pixhawk and OAK-D.

## 10. Records worth keeping

- **Decision record** for choices that affect compatibility, purchasing or architecture: context, options, choice, trade-offs, what would change your mind. Put these in `docs/decisions/`.
- **Debug entry** for any bug that took over 30 minutes: symptom, wrong guesses, root cause, fix. Put these in `docs/debugging_log.md`.

Create each file when you first need it. These become your interview evidence.

## 11. Are you becoming an engineer?

You should be able to do these without AI:

- [ ] Draw the ROS graph and justify each topic, service and rate.
- [ ] Say what happens when each sensor or link dies.
- [ ] Find a bug from logs and prove the root cause.
- [ ] Write a node with parameters, a service and a timeout from an empty file, using docs.
- [ ] Explain the mission state machine and defend its failsafes.
- [ ] Explain why stereo depth error grows with distance.
- [ ] Name one AI suggestion you rejected, and why.
