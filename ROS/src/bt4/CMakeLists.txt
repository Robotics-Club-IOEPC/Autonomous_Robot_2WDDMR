cmake_minimum_required(VERSION 3.8)
project(bt4)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

######################################################

set(THIS_PACKAGE_INCLUDE_DEPENDS
    rclcpp
    rclcpp_action
    ament_index_cpp
    behaviortree_cpp_v3
    nav2_msgs
    tf2_ros
    tf2_geometry_msgs
    visualization_msgs
    )

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_action REQUIRED)
find_package(nav2_msgs REQUIRED)
find_package(behaviortree_cpp_v3 REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(tf2_ros REQUIRED)  
find_package(tf2_geometry_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)

install(DIRECTORY
bt_xml launch
DESTINATION share/${PROJECT_NAME}
)

set(BEHAVIOR_SOURCES
src/navigation_behaviors.cpp 
)

include_directories(include)

add_executable(bt4 src/autonomy_node.cpp ${BEHAVIOR_SOURCES})
ament_target_dependencies(bt4 ${THIS_PACKAGE_INCLUDE_DEPENDS})

install(
  DIRECTORY include/
  DESTINATION include
)

# Install the executable
install(TARGETS
  bt4
  DESTINATION lib/${PROJECT_NAME})

######################################################

ament_export_include_directories(include)

ament_package()