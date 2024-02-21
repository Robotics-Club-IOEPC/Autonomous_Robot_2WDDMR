from setuptools import find_packages, setup

package_name = 'object_tracking'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name, ['config/object_track_params.yaml'])
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pawan',
    maintainer_email='shahpawan56@gmail.com',
    description='TODO: Package description',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'track_object = object_tracking.detect_object:main',
            'track_object_3d = object_tracking.detect_object_3d:main',
            'track_corner = object_tracking.detect_corner:main',
            'track_corner_3d = object_tracking.detect_corner_3d:main',
        ],
    },
)
