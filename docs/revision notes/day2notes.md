# Day 2 revision notes: ROS 2 parameters

Covers M1.2: changing the depth limits without editing code.

**Quick find:** mistakes (5), safety rules (6), commands (7), code templates (8), interview questions (9), self-test (10).

## 1. The big picture

**Problem:** 3.0 and 4.5 were written inside the code. A shallower pool meant editing Python and rebuilding.

**Solution:** make them **parameters**: named settings that belong to a node.

| Word | Meaning |
|---|---|
| **Parameter** | A named setting of one node, e.g. `warning_depth_m` |
| **Declare** | Tell ROS the name and the default value |
| **Default** | Used when nobody gives a value |
| **Override** | A value given at launch with `-p name:=value` |
| **Parameter callback** | A function ROS calls before accepting a change while running |

| Need | Use |
|---|---|
| A continuous stream of data | Topic |
| One question, one answer | Service |
| A setting that rarely changes | Parameter |

## 2. Declare, read, use

```python
# In __init__
self.declare_parameter('warning_depth_m', 3.0)                        # 1. declare
self.warning_depth_m = self.get_parameter('warning_depth_m').value    # 2. read

# In listener_callback
elif self.latest_depth > self.warning_depth_m:                        # 3. use
```

- The name in quotes is what ROS knows. It must match the name in the command exactly.
- `self.warning_depth_m` is your own Python copy.
- No `if` is needed for the default. ROS uses it when no value is given.

## 3. Refuse bad limits at startup

```python
if warning >= critical:
    return 'warning must be below critical'   # a reason, in text
if warning <= 0.0:
    return 'warning must be positive'
return ''                                     # no problem
```

This is the logic of `find_limit_problem`, shortened. In `__init__`:

```python
if problem:
    raise ValueError(problem)
```

| Limits (warning / critical) | Allowed? | Why |
|---|---|---|
| 3.0 / 4.5 | Yes | You get an early warning, then critical |
| 5.0 / 2.0 | No | Critical comes first, so there is no early warning |
| 3.0 / 3.0 | No | The `if` catches critical first, so the warning never appears |
| -1.0 / 4.5 | No | It warns even at the surface |
| 0.0 / 4.5 | No | It warns for almost the whole dive, so people ignore it |

Critical needs no check of its own: if warning is above 0 and critical is above warning, critical is above 0 too.

## 4. Changing a limit while the node runs

**The experiment:** I set the warning limit to 9.0 on a running node. ROS said `Set parameter successful`. I expected no warning, but it still came at 3.1 m.

**Why:** there are two copies of the number.

| Copy | After `param set` |
|---|---|
| ROS's parameter | 9.0 |
| `self.warning_depth_m` | Still 3.0, because `__init__` runs only once |

The startup check did not stop 9.0 either, for the same reason.

**The fix:** register a function that ROS calls before accepting a change.

```python
# In __init__
self.add_on_set_parameters_callback(self.on_parameter_change)
```

The function has four steps:

1. Start from the current limits.
2. Replace the ones being changed with the proposed values.
3. Check them. If they are bad, return `successful=False` with a reason.
4. Only then update `self`, and return `successful=True`.

| When | How to refuse | Result |
|---|---|---|
| At startup | `raise ValueError(...)` | The node does not start |
| While running | `return SetParametersResult(successful=False, reason=...)` | The change is refused and the node keeps running |

**Order matters:** to go from 3.0 / 4.5 to 5.0 / 6.0, set critical first. Setting the warning to 5.0 first is refused, because critical is still 4.5.

## 5. Mistakes I made, and the lesson

| Mistake | What happened | Fix |
|---|---|---|
| Wrote `self.warning_depth_m = 3.0` and expected `-p` to change it | The value was ignored, with no error | Declare the parameter, then read it |
| `if self.warning_depth_m is not None` before creating it | Would give `AttributeError` | Declare with a default; no `if` needed |
| Ran the code before the new lines were in the saved file | The old behaviour | Save, then check with `grep -n parameter` |
| Started the monitor without the publisher | Silence | `ros2 topic info /auv/depth`: is the publisher count 0? |
| `return ValueError(...)` | `TypeError: __init__() should return None` | `raise ValueError(...)` |
| The message said "must be positive" but `< 0` allowed 0.0 | The code and the message disagreed | `<= 0.0` |
| Expected `param set` to change the running code | The old limit stayed in use | A parameter callback |

**`return` or `raise`?** `return X` hands back X as a result. `raise X` stops and reports a problem. In an ordinary function, `return ValueError(...)` gives no error at all, so the bug stays hidden.

## 6. Safety rules for the AUV

1. **Refuse to start with bad limits.** That is safer than diving with them.
2. **"Successful" is not proof.** Check that the behaviour changed, not just the message.
3. **Check first, update after.** A refused change must leave the old limits untouched.
4. **Use one set of rules** for startup and for live changes, so they cannot drift apart.
5. **A misspelled parameter name is silently ignored at launch.** Check with `ros2 param get`.
6. **Not solved yet: NaN** ("not a number"). Every `<`, `>` and `>=` with NaN is False, so it passes the checks and the alarm never fires.
7. **Not solved yet: silence.** A dead sensor and a calm dive look the same. Day 3 fixes this.

## 7. Commands

| Command | What it does |
|---|---|
| `ros2 run auv_basics depth_monitor --ros-args -p warning_depth_m:=1.0 -p critical_depth_m:=2.0` | Starts the node with your own limits |
| `ros2 param list /depth_monitor` | Lists the node's parameters |
| `ros2 param get /depth_monitor warning_depth_m` | Reads the value ROS holds |
| `ros2 param set /depth_monitor warning_depth_m 1.0` | Changes it while running |
| `ros2 param dump /depth_monitor` | Prints all its parameters as YAML |
| `ros2 topic info /auv/depth` | Counts publishers and subscribers |

Write `1.0`, not `1`. ROS treats `1` as an integer and refuses it, because the default is a decimal.

## 8. Templates

Change the parts marked `CHANGE`. The example is a water temperature limit.

### Node with a checked parameter

```python
from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class TempMonitor(Node):
    def __init__(self):
        super().__init__('temp_monitor')
        # CHANGE: name and default. The default also sets the type.
        self.declare_parameter('max_temp_c', 60.0)
        self.max_temp_c = self.get_parameter('max_temp_c').value

        problem = self.find_problem(self.max_temp_c)
        if problem:
            raise ValueError(problem)  # refuse to start

        # Register this after the first read and check
        self.add_on_set_parameters_callback(self.on_parameter_change)
        self.subscription = self.create_subscription(
            Float32, '/auv/temp', self.temp_callback, 10)

    def find_problem(self, max_temp):
        if max_temp <= 0.0:  # CHANGE: your rules
            return f'max_temp_c ({max_temp}) must be positive'
        return ''

    def on_parameter_change(self, params):
        new_max = self.max_temp_c  # start from the current value
        for param in params:
            if param.name == 'max_temp_c':
                new_max = param.value  # the proposed value

        problem = self.find_problem(new_max)
        if problem:
            return SetParametersResult(successful=False, reason=problem)

        self.max_temp_c = new_max  # only after the check
        return SetParametersResult(successful=True)

    def temp_callback(self, msg):
        if msg.data > self.max_temp_c:
            self.get_logger().warn(
                f'Too hot: {msg.data:.1f} C (limit {self.max_temp_c} C)')


def main(args=None):
    rclpy.init(args=args)
    node = TempMonitor()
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

In `package.xml`, add `<depend>rcl_interfaces</depend>`.

### Parameter file

New: not used in the project yet. It saves typing long `-p` lists, and one file per pool can be kept in Git.

```yaml
depth_monitor:            # CHANGE: node name
  ros__parameters:        # two underscores
    warning_depth_m: 1.0
    critical_depth_m: 2.0
```

```bash
ros2 run auv_basics depth_monitor --ros-args --params-file shallow_pool.yaml
```

## 9. Interview questions

Say your answer aloud before reading the one here.

**What is a ROS 2 parameter?**
A named setting that belongs to one node. It has a type and a default, and can be changed at launch or while running without editing the code.

**Parameter, topic or service?**
A parameter is for settings, a topic for continuous data, and a service for one question and answer.

**What happens if you pass a parameter the node never declared?**
By default, it is ignored at launch without a warning. That makes a misspelled name dangerous.

**You changed a parameter and nothing happened. Why?**
The node probably read it once in `__init__` and still uses its own copy. Add a parameter callback, or read the parameter each time it is used.

**How do you reject a bad value at runtime?**
Register a function with `add_on_set_parameters_callback` and return `SetParametersResult(successful=False, reason=...)`.

**Why `raise` at startup but not while running?**
Before the dive, refusing to start is safe. During a dive, the node must keep monitoring, so it refuses only the change.

**Tell me about a time your assumption was wrong.**
Use section 4: I predicted that the new limit would be used, tested it, saw the warning at 3.1 m, and traced it to two copies of the value.

## 10. Test yourself

Answer without looking up. The section to check is in brackets.

1. What are the three steps for using a parameter? (2)
2. Why is a warning limit equal to the critical limit useless? (3)
3. Why does critical not need its own "must be positive" check? (3)
4. ROS says "successful" but the old limit is still used. Why? (4)
5. What is the difference between `return ValueError(...)` and `raise ValueError(...)`? (5)
6. The node starts but prints nothing. What do you check first? (5)
7. The limits are 3.0 and 4.5, and someone sets the warning to 9.0. If the code updated `self` before checking, what would ROS say, and which limit would the AUV use? (4, 6)

**Rebuild challenge 1:** delete `on_parameter_change` from `depth_monitor.py` and write it again without looking. The AI wrote this part, so it is not yours until you can do this. Setting 9.0 must be refused, and 1.0 must give the first warning at 1.1 m.

**Rebuild challenge 2:** add a `low_voltage_v` parameter to your Day 1 battery node, with a startup check. Docs allowed, no AI.
