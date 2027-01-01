# Day 1 revision notes: ROS 2 services

Covers the setup work (M0) and the first service (M1.1).

**Quick find:** mistakes (4), safety rules (5), commands (7), code templates (8), interview questions (9), self-test (10).

## 1. The big picture

```text
sensor_publisher ──/auv/depth (topic)──> depth_monitor ──/auv/get_depth (service)──> whoever asks
```

| Word | Meaning |
|---|---|
| **Node** | One running ROS program |
| **Topic** | A continuous stream; anyone can listen. Like a radio broadcast. |
| **Service** | One question, one answer. Like a phone call. |
| **Message type** | The shape of topic data, e.g. `Float32` |
| **Service type** | The shape of a question and its answer, e.g. `GetDepth` |
| **Callback** | A function ROS calls for you when something happens |

## 2. Our service type

File: `src/auv_interfaces/srv/GetDepth.srv`

```text
---
bool success
string message
float32 depth_m
```

- Above `---` is the question (empty here). Below is the answer.
- `depth_m` is a number, so code can compare it. Text like `'3.7 m'` would have to be taken apart first.
- The `_m` puts the unit in the name.
- Custom types live in their own package, because ROS generates code from them during the build.

## 3. How the service works in code

```python
# In __init__: start with "no data yet", and offer the service
self.latest_depth = None
self.service = self.create_service(
    GetDepth, '/auv/get_depth', self.get_depth_callback)

# In listener_callback: remember the newest depth
self.latest_depth = msg.data

# When someone asks
def get_depth_callback(self, request, response):
    if self.latest_depth is None:
        response.success = False
        response.message = 'No depth data available yet'
    else:
        response.success = True
        response.depth_m = self.latest_depth
    return response
```

**Pattern to remember:** the topic callback saves the value in `self`, and the service callback reads it.

- DDS carries data **between nodes**. `self` shares data **inside one node**.
- A plain variable like `depth` disappears when its function ends.

## 4. Mistakes I made, and the lesson

| Mistake | What happens | Fix |
|---|---|---|
| Used `depth` in another function | `NameError` | Save it as `self.latest_depth` |
| `if not self.latest_depth` | A real 0.0 m counts as "no data" | `is None` |
| Put a number in a `string` field | The node would crash when called | Use text for text, a number for `depth_m` |
| Edited `src/` without building | The old code still runs | `colcon build` |
| Ran all the tests in one paste | Test 3 read old data | Run steps one at a time |

## 5. Safety rules for the AUV

1. **`None` is not `0.0`.** `None` means "I don't know". `0.0` means "at the surface".
2. **Check `success` before using `depth_m`.** When it is false, `depth_m` is still 0.0.
3. **Always reply, even on failure,** and say why.
4. **Not solved yet:** if the sensor dies, the service keeps giving the last depth as if it were fresh. Day 3 fixes this.

## 6. The shutdown bug

**Symptom:** Ctrl+C gave `rcl_shutdown already called`.

**Cause:** `rclpy.init()` installs a handler that shuts ROS down on Ctrl+C. Our code then shut it down a second time.

**Proof:** `rclpy.ok()` printed `False` just before our own shutdown call.

**Fix:**

```python
if rclpy.ok():
    rclpy.shutdown()
```

**Method:** reproduce → read the traceback from the bottom up → form a theory → prove it → fix → test again.

## 7. Commands

| Command | What it does |
|---|---|
| `colcon build` | Builds `src/` into `install/` |
| `source install/setup.bash` | Tells **this terminal** about your packages |
| `ros2 run auv_basics depth_monitor` | Starts a node |
| `ros2 topic pub --once /auv/depth std_msgs/msg/Float32 "{data: 0.0}"` | Sends one fake reading |
| `ros2 service call /auv/get_depth auv_interfaces/srv/GetDepth` | Calls the service |
| `ros2 interface show auv_interfaces/srv/GetDepth` | Shows a type's fields |
| `ament_flake8 src/auv_basics` | Checks code style |

**Git:** `git add` chooses changes → `git commit` saves them on the laptop → `git push` uploads them.

`build/` and `install/` stay out of Git because anyone can recreate them from `src/`.

## 8. Templates

Each one is a complete file. Change the parts marked `CHANGE`. The example is a water temperature sensor.

### Every node has the same skeleton

1. Imports
2. A class that inherits from `Node`
3. `__init__`: give the node a name, then create its publishers, subscribers, services and timers
4. Callbacks: your logic goes here
5. `main()`: init → create → spin → clean up

### Publisher: sends data repeatedly

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32  # CHANGE: message type


class TempPublisher(Node):
    def __init__(self):
        super().__init__('temp_publisher')  # CHANGE: node name
        # type, topic name, queue size
        self.publisher = self.create_publisher(Float32, '/auv/temp', 10)
        # period in seconds, function to call
        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self):
        msg = Float32()
        msg.data = 24.5  # CHANGE: your real value
        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = TempPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Subscriber: reacts when data arrives

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32  # CHANGE: same type as the publisher


class TempSubscriber(Node):
    def __init__(self):
        super().__init__('temp_subscriber')
        self.latest_temp = None  # nothing received yet
        # type, topic name, function to call, queue size
        self.subscription = self.create_subscription(
            Float32, '/auv/temp', self.temp_callback, 10)

    def temp_callback(self, msg):
        self.latest_temp = msg.data
        self.get_logger().info(f'Temperature: {msg.data:.1f} C')  # CHANGE


def main(args=None):
    rclpy.init(args=args)
    node = TempSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Service server: answers a question

```python
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger  # CHANGE: service type


class TempServer(Node):
    def __init__(self):
        super().__init__('temp_server')
        self.latest_temp = None  # normally filled by a subscriber
        # type, service name, function to call
        self.service = self.create_service(
            Trigger, '/auv/get_temp', self.get_temp_callback)

    def get_temp_callback(self, request, response):
        if self.latest_temp is None:
            response.success = False
            response.message = 'No temperature yet'
        else:
            response.success = True
            response.message = f'{self.latest_temp:.1f} C'
        return response  # never forget this


def main(args=None):
    rclpy.init(args=args)
    node = TempServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Service client: asks the question

New: so far we have only asked from the terminal with `ros2 service call`. This does it from code.

```python
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger  # CHANGE: same type as the server


def main(args=None):
    rclpy.init(args=args)
    node = Node('temp_client')
    client = node.create_client(Trigger, '/auv/get_temp')
    try:
        if not client.wait_for_service(timeout_sec=3.0):
            node.get_logger().error('Service is not available')
            return
        # call_async returns at once; the answer arrives later in "future"
        future = client.call_async(Trigger.Request())
        rclpy.spin_until_future_complete(node, future, timeout_sec=3.0)
        if not future.done():
            node.get_logger().error('No answer in time')
            return
        response = future.result()
        if response.success:  # always check before using the data
            node.get_logger().info(response.message)
        else:
            node.get_logger().warn(f'Failed: {response.message}')
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Side by side

| | Create it with | You write |
|---|---|---|
| Publisher | `create_publisher(Type, name, queue)` | Something that calls `publish(msg)` |
| Timer | `create_timer(seconds, callback)` | `callback(self)` |
| Subscriber | `create_subscription(Type, name, callback, queue)` | `callback(self, msg)` |
| Service server | `create_service(Type, name, callback)` | `callback(self, request, response)`, returning `response` |
| Service client | `create_client(Type, name)` | `call_async(request)`, then wait for the answer |

### Add a new node to a package

1. Save the file in `src/auv_basics/auv_basics/my_node.py`.
2. Register it in `setup.py`, under `console_scripts`:

   ```python
   'my_node = auv_basics.my_node:main',
   ```

   This reads as: command name = package.file:function
3. In `package.xml`, add a `<depend>` line for each new ROS package you import.
4. Build, source and run:

   ```bash
   cd ~/abdhija_ws
   colcon build --packages-select auv_basics
   source install/setup.bash
   ros2 run auv_basics my_node
   ```

### Create a new Python package

```bash
cd ~/abdhija_ws/src
ros2 pkg create my_package --build-type ament_python --dependencies rclpy std_msgs
```

### Create a custom service type

1. Write `srv/MyType.srv` in `auv_interfaces`: question, then `---`, then answer.
2. Add `"srv/MyType.srv"` to `rosidl_generate_interfaces` in its `CMakeLists.txt`.
3. Build, source, and check it with `ros2 interface show auv_interfaces/srv/MyType`.

## 9. Interview questions

Say your answer aloud before reading the one here.

**What is a ROS 2 node?**
One program with one clear job. Nodes communicate through topics, services and actions, so each can be tested or replaced separately.

**Topic or service?**
A topic is for continuous data that many nodes may need. A service is for an occasional question that needs one answer.

**What does `rclpy.spin()` do?**
It keeps the node running and calls the callbacks when messages, timers or requests arrive. Without it, no callbacks run.

**What is DDS?**
The middleware under ROS 2. It lets nodes find each other and carries the data, with no central master as in ROS 1.

**What does the 10 in `create_publisher` mean?**
The queue depth: how many recent messages are kept if they can't be handled straight away. With the default settings, the oldest are dropped first.

**What happens if a callback is slow?**
By default, a node runs one callback at a time, so a slow one delays all the others. Keep callbacks short.

**Why a custom service and not `Trigger`?**
`Trigger` can only return text. Ours returns depth as a number with a clear unit, plus whether it is valid.

**Tell me about a bug you fixed.**
Use section 6: symptom, cause, proof, fix. Saying how you *proved* the cause is the strongest part.

## 10. Test yourself

Answer without looking up. The section to check is in brackets.

1. Why does `latest_depth` start as `None` and not `0.0`? (5)
2. How does the service callback get a value that arrived in another function? (3)
3. Why is `if not self.latest_depth` wrong? (4)
4. What must a caller check before using `depth_m`? (5)
5. Why did Ctrl+C crash the node, and how was that proved? (6)
6. You changed the code but nothing changed when you ran it. Why? (4)
7. Topic or service: holding depth at 1.5 m, and checking depth once before the mission? Why? (1)

**Rebuild challenge:** in an empty file, write a node that listens to `/auv/battery` (`Float32`) and answers a `Trigger` service with the latest voltage. Docs allowed, no AI.
