import os
from setuptools import setup
from glob import glob

package_name = 'minibot_ros2'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maverick',
    maintainer_email='utaroverexec@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'health_tracker = minibot_ros2.healthTracker:main',
            'gps_publisher = minibot_ros2.gpsPublisher:main',
            'camera_publisher = minibot_ros2.cameraPublisher:main',
            'battery_publisher = minibot_ros2.batteryPublisher:main',
            'drivebase_publisher = minibot_ros2.drivebasePublisher:main',
            'arm_publisher = minibot_ros2.armPublisher:main',
            'drill_publisher = minibot_ros2.drillPublisher:main',
            # 'test_publisher = minibot_ros2.testPublisher:main',
        ],
    },
)
