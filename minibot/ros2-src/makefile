all:
	colcon build --symlink-install --packages-skip-up-to rplidar_ros
	. ./install/setup.sh
setup-build:
	. /opt/ros/dashing/setup.sh
	make all
launch:
	ros2 launch minibot_ros2 launch.py

clean:
	rm -rf build/ log/ install/
