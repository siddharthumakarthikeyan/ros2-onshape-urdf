# test_package/launch/rviz.launch.py
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _read_text(p: str) -> str:
    with open(p, "r") as f:
        return f.read()


def generate_launch_description():
    use_gui = LaunchConfiguration("use_gui")
    launch_rviz = LaunchConfiguration("launch_rviz")

    # Launch args
    args = [
        DeclareLaunchArgument("use_gui", default_value="true",
                              description="Launch joint_state_publisher_gui"),
        DeclareLaunchArgument("launch_rviz", default_value="true",
                              description="Launch RViz2"),
    ]

    pkg_share = get_package_share_directory("test_package")

    # Prefer installed path; fallback to source path
    installed_urdf = os.path.join(pkg_share, "test_package", "robot.urdf")
    src_urdf = os.path.join(os.path.dirname(__file__), "..", "test_package", "robot.urdf")
    urdf_path = installed_urdf if os.path.exists(installed_urdf) else src_urdf
    if not os.path.exists(urdf_path):
        raise FileNotFoundError(f"URDF not found at:\n  {installed_urdf}\n  {src_urdf}")

    robot_description = _read_text(urdf_path)

    # RViz config inside the package (if present)
    rviz_config = os.path.join(pkg_share, "rviz", "loader_vis.rviz")
    rviz_args = ["-d", rviz_config] if os.path.exists(rviz_config) else []

    rsp = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{"use_sim_time": False, "robot_description": robot_description}],
    )

    jsp_gui = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        name="joint_state_publisher_gui",
        output="screen",
        condition=IfCondition(use_gui),
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=rviz_args,
        condition=IfCondition(launch_rviz),
    )

    return LaunchDescription(args + [rsp, jsp_gui, rviz])
