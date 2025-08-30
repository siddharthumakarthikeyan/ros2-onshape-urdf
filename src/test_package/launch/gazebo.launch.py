# telenex_diffbot/launch/gazebo.launch.py
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def _read_text(path: str) -> str:
    with open(path, "r") as f:
        return f.read()

def generate_launch_description():
    pkg = "telenex_diffbot"

    # Installed path (after colcon build)
    installed_urdf = os.path.join(
        get_package_share_directory(pkg),
        "telenex_diffbot",
        "robot.urdf",
    )

    # Source path (works even before install step copies files)
    src_urdf = os.path.join(
        os.path.expanduser("~"),
        "ros2_ws", "src", "telenex_diffbot", "telenex_diffbot", "robot.urdf"
    )

    if os.path.exists(installed_urdf):
        urdf_path = installed_urdf
    elif os.path.exists(src_urdf):
        urdf_path = src_urdf
    else:
        raise FileNotFoundError(
            "URDF not found at either path:\n"
            f"  {installed_urdf}\n"
            f"  {src_urdf}\n"
            "Make sure the file exists, then rebuild and source your workspace."
        )

    robot_description = _read_text(urdf_path)

    rsp = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{
            "use_sim_time": True,
            "robot_description": robot_description,
        }],
    )

    return LaunchDescription([rsp])
