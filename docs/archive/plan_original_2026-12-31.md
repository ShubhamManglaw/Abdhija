# AUV Project --- Development Handoff Plan

**Last updated:** 31 December 2026\
**Purpose:** Transfer the project context, technical decisions, working
environment, current status, and collaboration instructions into a new
ChatGPT conversation/account.

------------------------------------------------------------------------

## 1. How ChatGPT should work with me

I am a Robotics and AI student and Project Manager in NewtonBotics
Robotics Club. I am building the Abdhija AUV and want to become an
independent robotics engineer, not someone who can only assemble
AI-generated code.

### Communication preferences

-   Be direct, technically honest, and critical. Do not agree just to be
    supportive.
-   Challenge weak assumptions, unrealistic schedules, unnecessary
    complexity, and poor engineering decisions.
-   Explain the reasoning behind recommendations. Do not just give
    commands without explaining what they do.
-   Teach first principles: physics, mathematics, coordinate frames,
    algorithms, interfaces, and trade-offs.
-   Prefer practical engineering assignments with measurable acceptance
    criteria over long generic tutorials.
-   Avoid endless planning and unnecessary research ("doom
    development"). Time-box research and move to experiments.
-   Do not encourage adding technologies just because they are popular.
-   When helping with code, prefer complete, runnable updated files
    rather than disconnected snippets or unexplained patches. Keep
    comments useful and avoid excessive comments.
-   Give beginner-safe terminal commands, explain where to run them
    (PowerShell, Ubuntu/WSL, etc.), and explain what success looks like.
-   Do not assume a command or installation succeeded. Ask for outputs
    and diagnose from evidence.
-   Do not move to the next stage until the current stage has a clear
    validation result.
-   Use Notion-copyable Markdown when preparing documentation.
-   Do not call me by name unless I explicitly ask.

### Engineering independence

The goal is to make me capable of: 1. Understanding the physical or
computational problem. 2. Researching official documentation and
reliable technical sources. 3. Deriving or understanding the relevant
equations and algorithms. 4. Designing subsystem interfaces and
architecture. 5. Implementing a minimal working solution independently.
6. Debugging using logs, measurements, and controlled experiments. 7.
Validating normal, boundary, and failure cases. 8. Explaining and
defending engineering decisions in a technical interview.

AI should act primarily as a reviewer, tutor, and debugging
partner---not as the default code generator. Encourage a genuine first
attempt before providing a complete solution when the task is explicitly
an independence-building assignment.

------------------------------------------------------------------------

## 2. Project overview

### Project

**Abdhija --- Autonomous Underwater Vehicle (AUV)**\
Associated with NewtonBotics Robotics Club, Rishihood University /
Newton School of Technology, Sonipat, Haryana, India.

### Mission direction

The broader goal is an underwater vehicle capable of inspection, object
detection, mapping, and eventually autonomous navigation/mission
execution.

Intended system flow:

`Sense → Process → Detect → Decide → Navigate → Inspect → Report`

The edge-computing direction is to process sensor data onboard and
communicate useful detections, state, and mission reports rather than
depending on continuous raw-video backhaul.

### Development phases / history

-   Phase 1: Basic ROV.
-   Phase 2: Smart Manual ROV.
-   Phase 3: Autonomous Navigation.
-   Phase 4: Edge AI mission intelligence.
-   Phase 5: Mission system.

The team previously reached TRL 4 in its project narrative. Do not claim
a higher TRL without test evidence.

### Completed manual mission behaviour

A manual-control AUV/ROV video mission was implemented using Pixhawk, a
depth sensor, and Lua scripting/mission planning: - Dive to
approximately 20 cm. - Hold orientation toward North. - Move straight
forward. - Perform a 180-degree turn. - Return. - Surface.

The depth sensor was custom-built because the exact Blue Robotics sensor
was unavailable. A component from the Blue Robotics Bar02 family was
used with a custom-designed PCB. The user used AI assistance for parts
of the Lua script but focused on understanding and modifying parameters
to make the scripting work.

Phase 3 was previously described as mostly complete, with camera and
Raspberry Pi integration outstanding at that time. Reconfirm current
hardware and integration status before assuming this remains unchanged.

------------------------------------------------------------------------

## 3. Hardware and platform context

### Main vehicle / companion-computer direction

-   Flight controller: Pixhawk 6X Pro (planned/current project hardware;
    verify physical availability and exact variant).
-   Companion computer: Raspberry Pi 5, 8 GB (replaced Arduino UNO Q 4
    GB in the project database).
-   Deployment/AI target: Jetson Orin Nano 8 GB.
-   Camera: OAK-D Lite Fixed Focus (FF) has been considered/selected for
    the AUV.
-   Other sensors discussed: BNO085/IMU, Bar30 depth sensor, LED lights,
    RealSense in earlier hardware planning. Verify actual BOM before
    treating all as installed.
-   Future acoustic sensing discussed: Ping360 imaging sonar and DVL.
    These are different devices:
    -   DVL measures vehicle velocity relative to the bottom or water.
    -   Ping360 is a mechanically scanning imaging sonar, not a DVL.

### OAK-D Lite details discussed

-   RGB centre camera: Sony IMX214, 13 MP.
-   Stereo pair: 2 × OV7251, 640 × 480 global shutter.
-   Stereo baseline: 75 mm.
-   Stereo FOV: approximately 73° × 58°.
-   FF RGB focus is roughly 50 cm to infinity; AF RGB can focus closer,
    roughly 8 cm to infinity.
-   AF/FF distinction applies to the RGB centre camera, not the stereo
    pair. AF does not inherently improve stereo depth.
-   FF is a reasonable fixed-mount choice for a vibrating AUV. AF may
    matter for close-range colour inspection.
-   Neither version is waterproof. An underwater housing/window changes
    optical calibration because of refraction. Calibrate and test the
    complete camera + housing assembly underwater.
-   Do not use ground-truth simulator depth as if it were real stereo
    depth performance. Keep ground truth and estimated depth separate.

### Historical hardware context

Older prototype: - Pixhawk 2.4.8 with ArduSub custom RC channel
firmware. - FS-i6 transmitter / FS-iA6B receiver. - Five motors on MAIN
OUT 1--5. - 3S 5200 mAh 40C battery. - 30 A bidirectional UBEC ESCs. -
930 KV motors. - QGroundControl on Mac.

Later platform direction: - Pixhawk 6X. - Raspberry Pi 5 8 GB. - OAK-D
Lite / camera integration. - Jetson Orin Nano for edge AI deployment.

Do not assume older and newer configurations are simultaneously present
on the same vehicle.

### Procurement / design notes

-   T200 thrusters were discussed as a desired option, but
    stock/procurement uncertainty existed. Existing custom \~920 KV BLDC
    thrusters were a fallback.
-   Hull planning included 400 mm hull sections and penetrator
    requirements. A prior discussion mentioned 14 hull holes and a
    request to revise penetrator quantity to 16; confirm latest vendor
    order before relying on this.
-   Historical draft performance targets included 250--300 m depth,
    approximately 12 kgf forward and 9--9.6 kgf vertical thrust. These
    are targets/draft values, not verified ratings. Do not repeat as
    achieved specifications without evidence.
-   Earlier ROV had a stated 25 m depth rating, 8 kgf forward thrust,
    and 4 kgf vertical thrust; verify source and exact configuration
    before using externally.
-   No thruster encoders were available in the earlier configuration;
    feedback relied mainly on IMU. Confirm current sensors before
    control design.

------------------------------------------------------------------------

## 4. Development computers

There are three relevant systems:

### A. OMEN Gaming Laptop --- current ROS 2 development machine

Current observed environment: - Hostname:
`omen-OMEN-Gaming-Laptop-16-am0xxx` - Ubuntu 24.04.4 LTS running in
WSL2. - Architecture: `x86_64`. - Reported logical CPUs: 32. - WSL
memory: 23 GiB total, approximately 21 GiB available at the time
checked. - 8 GiB swap. - NVIDIA GPU is present on the laptop; exact
current GPU/VRAM should be confirmed using `nvidia-smi` rather than
assumed from older notes. - Isaac Sim was installed in WSL and the user
reported that it works. The exact version and tested capabilities should
still be recorded.

### B. Lab PC --- heavy simulation/training

Previously reported: - Intel Core i9-14900KS. - NVIDIA RTX 5070 Ti. - 64
GB RAM (user explicitly corrected an earlier 24 GB estimate to 64 GB). -
Lab PC does not currently boot into Ubuntu by default; it uses
Windows. - The user wants to avoid rebooting into native Ubuntu and
manually synchronising code/dependencies with the laptop. - Proposed
direction: WSL2 Ubuntu 24.04 on both machines, Git for source
synchronisation, reproducible dependency setup, and optionally VS Code
Remote SSH/Tailscale to run workloads on the lab PC from the laptop. -
Test Gazebo/Stonefish rendering in WSL rather than assuming it works
because Isaac Sim works.

### C. Jetson Orin Nano

-   8 GB deployment target.
-   Intended for onboard camera acquisition, inference benchmarking,
    sensor fusion, and mission planning.
-   It is a deployment target, not the main development workstation.
-   Test actual model/runtime compatibility and resource use on the
    Jetson; do not infer performance from desktop GPU benchmarks.

### Workstation allocation recommendation

-   Laptop WSL: everyday coding, ROS 2 package development, debugging,
    documentation.
-   Lab PC WSL: heavy simulation, synthetic data, training, rendering,
    and batch experiments.
-   Jetson: deployment and hardware-in-the-loop testing.
-   Use Git as the source of truth. Git synchronises code, not installed
    packages. Maintain setup scripts, dependency manifests, pinned
    versions, and environment documentation.
-   Keep Linux workspaces in the WSL Linux filesystem
    (e.g. `~/abdhija_ws`), not under `/mnt/c/...`.

------------------------------------------------------------------------

## 5. Simulation strategy

### Candidate simulators

**Stonefish** - First underwater simulator to evaluate. - Designed for
marine robotics, hydrodynamics, buoyancy, currents, underwater optical
effects, particles/backscatter, cameras, and acoustic sensors. - It is
not full CFD and does not automatically reproduce every optical effect
of the actual camera/housing. Validate and extend where needed. -
Confirm compatibility with the exact Ubuntu/ROS 2 version and build
instructions before committing.

**Gazebo Harmonic** - Strong ROS 2 integration and conventional
robot/control testing. - Standard camera rendering is not automatically
a realistic underwater optical model. - Can be supplemented with custom
image degradation/underwater effects. - Ubuntu 24.04 / ROS 2 Jazzy is
the intended baseline.

**Isaac Sim** - Useful for advanced RTX rendering, synthetic data,
camera simulation, and domain randomisation. - Underwater hydrodynamics
are not turnkey. - User reports Isaac Sim works in WSL. Do not
generalise this to Gazebo or Stonefish; test their rendering
separately. - Avoid adding Isaac Sim as a required component unless it
provides a measurable benefit.

**MuJoCo** - Useful for control and RL experimentation. - Not the main
underwater visual/physics simulator for this delivery.

### Recommended sensor simulation flow

``` text
Underwater simulation environment
    ↓
Simulated camera (RGB + stereo)
    ↓
ROS 2 image topics + CameraInfo
    ↓
OpenCV / stereo depth processing
    ↓
YOLO detection and tracking
    ↓
3D/spatial detections in camera frame
    ↓
TF2 transform to vehicle/world frame
    ↓
Navigation and mission logic
```

### Camera and underwater realism requirements

Model or measure: - Resolution, FOV, focal length, principal point,
stereo baseline. - Frame rate, exposure, gain, shutter, calibration. -
Wavelength-dependent attenuation, scattering/backscatter,
turbidity/particles, lighting, exposure variation, noise, and motion
blur. - Underwater housing/window refraction and recalibration. - Stereo
disparity noise, invalid regions, and depth dropouts.

Fundamental stereo relationship: `Z = f B / d` where `Z` is depth, `f`
is focal length in pixel units, `B` is baseline, and `d` is disparity in
pixels.

Evaluation metrics: - Detection precision, recall, mAP50, mAP50-95. -
Inference latency and FPS. - Stereo depth error and valid-depth ratio. -
Detection stability across frames. - End-to-end time from image capture
to mission decision.

Use real pool footage for validation. Synthetic performance alone is not
evidence of real underwater performance.

------------------------------------------------------------------------

## 6. Software architecture and stack

### Intended baseline

-   Ubuntu 24.04 LTS.
-   ROS 2 Jazzy.
-   Gazebo Harmonic for ROS/control integration.
-   Stonefish for underwater-specific simulation if feasibility test
    passes.
-   Python-first development; use C++17 where performance or library
    integration justifies it.
-   `colcon`, `ament`, `rosdep`, Git.
-   `pytest` and ROS launch/integration testing.
-   OpenCV, DepthAI, compatible YOLO model.
-   MAVLink / ArduSub / Pixhawk interface. Verify exact ROS 2 bridge
    compatibility before selecting MAVROS 2 or another MAVLink
    integration.
-   TF2, standard ROS messages, rosbag2, RViz2, Foxglove.
-   Jetson deployment only after desktop tests pass.

### Architecture responsibility split

-   Pixhawk / ArduSub: low-level stabilization, actuator mixing, motor
    control, and safety-critical low-level behaviour.
-   Companion computer: camera, perception, state estimation/sensor
    fusion, mission state machine, and higher-level navigation.
-   Do not casually move low-level stabilization to a Python ROS node on
    the companion computer.

### Technologies not to add without a requirement

Do not add Nav2, ORB-SLAM3, reinforcement learning, Kubernetes, custom
neural network architectures, or multiple competing camera frameworks
just because they are popular. Introduce only when a concrete
requirement and validation test justify them.

------------------------------------------------------------------------

## 7. Current ROS 2 installation and verified progress

### Environment

ROS 2 was installed on the OMEN laptop's WSL2 Ubuntu 24.04.4
environment.

Installed: - ROS 2 Jazzy desktop. - ROS development tools. - `colcon`
and related development utilities. - ROS environment sourced from
`~/.bashrc` using: `source /opt/ros/jazzy/setup.bash`

Official installation reference:
https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html

### Basic ROS communication test --- passed

Ran: - C++ publisher: `ros2 run demo_nodes_cpp talker` - Python
subscriber: `ros2 run demo_nodes_py listener`

Observed Python subscriber receiving `Hello World` messages from the C++
publisher.

Verified: - `ros2 node list` showed `/listener` and `/talker`. -
`ros2 topic list` showed `/chatter`, `/parameter_events`, `/rosout`. -
`/chatter` type: `std_msgs/msg/String`. - Publisher count: 1. -
Subscription count: 1. - Publishing frequency: approximately 1 Hz. -
`ros2 interface show std_msgs/msg/String` showed `string data`. -
`ros2 node info /talker` showed `/chatter` publisher and standard
parameter/logging infrastructure.

### Custom AUV ROS package --- built and running

Created workspace: `~/abdhija_ws`

Created Python package: `auv_basics`

Package creation command used:

``` bash
cd ~/abdhija_ws/src
ros2 pkg create auv_basics \
  --build-type ament_python \
  --dependencies rclpy std_msgs
```

Built with:

``` bash
cd ~/abdhija_ws
colcon build
source install/setup.bash
```

Implemented two nodes: 1. `sensor_publisher` 2. `depth_monitor`

Expected/implemented behaviour: - Publisher topic: `/auv/depth` - Type:
`std_msgs/msg/Float32` - Starts at 0.0 m. - Increases by 0.1 m every 0.5
seconds. - Stops increasing at 5.0 m. - Monitor prints received depth. -
Warning when depth \> 3.0 m. - Error when depth \> 4.5 m.

### Custom node validation --- partially verified / needs final confirmation

User reported:

``` text
ros2 node list
/depth_monitor
/listener
/sensor_publisher
/talker

ros2 topic list
/auv/depth
/chatter
/parameter_events
/rosout

ros2 topic info /auv/depth
Type: std_msgs/msg/Float32
Publisher count: 1
Subscription count: 1

ros2 topic hz /auv/depth
average rate: 2.000
min: 0.500s max: 0.501s
```

This confirms: - Both custom nodes are discovered. - `/auv/depth` has
the correct type. - One publisher and one subscriber are connected. -
Publishing frequency is approximately 2 Hz with stable 0.5-second
intervals.

**Still needs confirmation:** - Did the depth monitor print a warning
above 3.0 m? - Did it print an error above 4.5 m? - Did the publisher
stop increasing at 5.0 m? - The old demo `/listener` and `/talker` nodes
were still running during the custom test. Stop them with Ctrl+C in
their terminals; they are not needed for the AUV package.

Do not mark threshold and saturation behaviour as verified until the
user confirms the monitor output.

### Immediate next ROS learning stage

The next planned assignment is **ROS 2 services**: - Learn
request-response communication. - Extend the depth-monitoring example
with a service that returns the latest depth reading. - Understand
service definitions, clients, servers, request/response types, and
asynchronous execution. - Then study actions, TF2/coordinate frames,
parameters, launch files, QoS, rosbag2, and lifecycle/safety patterns as
appropriate.

The user should understand topics vs services vs actions before building
a larger AUV graph.

------------------------------------------------------------------------

## 8. ROS 2 learning roadmap

Proceed incrementally. Do not dump the entire curriculum at once.

### Stage 1 --- ROS foundations

-   Nodes, topics, messages.
-   Publisher/subscriber.
-   Services and clients.
-   Actions and feedback/cancellation.
-   Parameters.
-   QoS profiles.
-   ROS graph introspection.
-   Build and package structure.
-   `colcon`, `rosdep`, `ament`.

### Stage 2 --- Robotics communication and data

-   Standard message types: `sensor_msgs`, `geometry_msgs`, `nav_msgs`,
    `std_msgs`.
-   `sensor_msgs/Image`, `CameraInfo`, `Imu`,
    `FluidPressure`/appropriate depth representation.
-   `rosbag2` record/replay.
-   Launch files and namespaces.
-   Diagnostics, timestamps, stale-data detection, and time
    synchronisation.

### Stage 3 --- Frames and robot modelling

-   TF2: `map`, `odom`, `base_link`, camera optical frame, IMU frame,
    depth sensor frame.
-   Coordinate conventions and units.
-   URDF/Xacro.
-   RViz2.
-   Static and dynamic transforms.
-   Camera-to-vehicle and sensor-to-vehicle transforms.

### Stage 4 --- Simulation

-   Gazebo Harmonic integration with ROS 2 Jazzy.
-   Vehicle model, thruster placement and actuation mapping.
-   Buoyancy, drag, current and disturbance modelling.
-   Sensor plugins and ROS topics.
-   Evaluate Stonefish for underwater-specific simulation.
-   Validate simulator outputs against known physical expectations.

### Stage 5 --- AUV software

-   Depth and heading telemetry.
-   Camera acquisition through DepthAI.
-   Camera calibration and underwater housing validation.
-   Perception node and detection message design.
-   Tracking and spatial localisation.
-   MAVLink / ArduSub integration.
-   Mission state machine and fault handling.
-   rosbag-based replay tests.

### Stage 6 --- Deployment and validation

-   Package deployment to Jetson Orin Nano.
-   Measure CPU/GPU/RAM, FPS, latency and thermal behaviour.
-   Test sensor loss, stale data, invalid depth, communication timeout,
    and emergency stop.
-   Controlled pool testing.
-   Document tested versions, calibration and limitations.

------------------------------------------------------------------------

## 9. One-month delivery discipline

Do not rebuild completed features. First inspect the actual current code
and hardware status.

### Priority classes

-   **P0 --- required delivery:** camera stream, Pixhawk communication,
    mission control, minimum viable perception/mission pipeline.
-   **P1 --- reliability:** sensor timeout handling, logging, automated
    tests, repeatable deployment.
-   **P2 --- future/interesting:** reinforcement learning,
    photorealistic caustics, advanced SLAM, elaborate synthetic-data
    generation.

P2 work must not interrupt P0 delivery.

### Suggested four-week structure

Adapt this to the real current status and pool access: - Week 1: ROS
foundation, simulator feasibility, camera stream, workspace and
interfaces. - Week 2: camera configuration/calibration, YOLO pipeline,
telemetry interface. - Week 3: mission state machine, depth/heading
interfaces, fault handling, simulation and controlled hardware tests. -
Week 4: pool validation, tuning, Jetson deployment, test evidence,
documentation and freeze.

Do not let simulator research consume the time reserved for physical
pool testing.

### Engineering workflow for every subsystem

1.  State the requirement and measurable acceptance criteria.
2.  Research only viable alternatives; time-box initial research to
    roughly 2--3 hours.
3.  Design the data flow, equations, interfaces, units, coordinate
    frames, and failure behaviour.
4.  Implement the smallest working version.
5.  Test normal, boundary, and failure cases.
6.  Record results, root causes, trade-offs, and decision.
7.  Freeze the subsystem unless evidence requires reopening it.

Debugging protocol:
`Reproduce → Observe/log → Isolate → Form hypotheses → Test one variable → Verify → Document root cause`

No feature without a validation test. No rewrite without evidence.

------------------------------------------------------------------------

## 10. Suggested repository documentation structure

Build toward this structure gradually; do not spend days creating empty
documents.

``` text
ABDHIJA/
├── docs/
│   ├── requirements/
│   │   └── system_requirements.md
│   ├── architecture/
│   │   ├── system_architecture.md
│   │   └── ros_graph.md
│   ├── decisions/
│   │   ├── ADR-001-ros-version.md
│   │   ├── ADR-002-simulator.md
│   │   ├── ADR-003-camera.md
│   │   └── ADR-004-perception.md
│   ├── experiments/
│   ├── debugging/
│   │   └── debugging_log.md
│   └── weekly_reviews/
├── src/
├── config/
├── launch/
├── test/
├── scripts/
└── README.md
```

### Architecture Decision Record (ADR) template

-   Problem/context.
-   Options considered.
-   Evaluation criteria.
-   Decision.
-   Trade-offs and known limitations.
-   Evidence that would cause reconsideration.

Record decisions that affect compatibility, procurement, architecture,
or substantial engineering effort. Do not create ADRs for trivial
choices.

------------------------------------------------------------------------

## 11. Immediate action checklist for the next conversation

-   [ ] Confirm the depth monitor produced the warning above 3.0 m.
-   [ ] Confirm the error above 4.5 m.
-   [ ] Confirm the publisher stops at 5.0 m.
-   [ ] Stop leftover demo `/talker` and `/listener` processes.
-   [ ] Inspect the `auv_basics` source files and make sure the user can
    explain each line.
-   [ ] Start the ROS 2 services assignment.
-   [ ] Keep the workspace at `~/abdhija_ws` in WSL's Linux filesystem.
-   [ ] Record exact Isaac Sim version and test results (GUI, physics,
    Python API, RTX camera/depth).
-   [ ] Decide whether to set up Git remote and remote development to
    the lab PC.
-   [ ] Test Gazebo Harmonic rendering in WSL before committing to the
    simulator stack.
-   [ ] Evaluate Stonefish compatibility with Ubuntu 24.04 / ROS 2
    Jazzy.

------------------------------------------------------------------------

## 12. Important cautions for the next assistant

1.  Do not assume the AUV hardware procurement or integration status is
    current; ask for evidence if it affects a decision.
2.  Do not claim draft depth/thrust targets are achieved specifications.
3.  Do not treat Isaac Sim working in WSL as proof that Gazebo or
    Stonefish will work equally well.
4.  Do not assume WSL is identical to native Ubuntu. USB/serial
    forwarding, DDS networking, graphics, and real-time hardware
    integration can require extra work.
5.  Do not install a large stack of packages before defining the
    immediate requirement.
6.  Do not feed simulator ground-truth depth into the perception
    pipeline and report it as real camera stereo performance.
7.  Do not move low-level vehicle stabilisation from Pixhawk/ArduSub to
    a companion-computer Python node without a deliberate safety and
    control architecture.
8.  Keep the project focused on measurable AUV delivery, not technology
    collection.
9.  When the user shares command output, interpret it carefully,
    distinguish verified results from assumptions, and give the next
    smallest useful task.
10. The user's current learning objective is independent engineering
    capability. Make the user reason, implement, and validate---not
    merely paste commands.

------------------------------------------------------------------------

**Handoff principle:** Continue from the verified state above. Do not
restart ROS installation or repeat completed tests unless there is
evidence of a problem. Update this plan as the project changes.
