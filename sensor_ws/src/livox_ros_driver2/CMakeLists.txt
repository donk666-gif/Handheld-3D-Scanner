cmake_minimum_required(VERSION 3.0)
project(livox_ros_driver2)

# 强制设置版本为 ROS1
set(ROS_EDITION "ROS1")

#---------------------------------------------------------------------------------------
# 基础配置与版本
#---------------------------------------------------------------------------------------
include(cmake/version.cmake)
message(STATUS "livox_ros_driver2 version: ${LIVOX_ROS_DRIVER2_VERSION}")

# 添加 ROS1 构建宏定义
add_definitions(-DBUILDING_ROS1)

# 设置 C++ 标准
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

#---------------------------------------------------------------------------------------
# 寻找依赖包
#---------------------------------------------------------------------------------------
find_package(Boost 1.54 REQUIRED COMPONENTS
  system
  thread
  chrono
)

# ROS1 核心组件
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  sensor_msgs
  std_msgs
  message_generation
  rosbag
  pcl_ros
)

# PCL 点云库
find_package(PCL REQUIRED)

# 检查 APR (用于时间同步等底层功能)
find_package(PkgConfig)
pkg_check_modules(APR apr-1)

#---------------------------------------------------------------------------------------
# 消息生成 (CustomMsg)
#---------------------------------------------------------------------------------------
add_message_files(FILES
  CustomPoint.msg
  CustomMsg.msg
)

generate_messages(DEPENDENCIES
  std_msgs
)

#---------------------------------------------------------------------------------------
# Catkin 导出配置
#---------------------------------------------------------------------------------------
catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs message_runtime pcl_ros
)

#---------------------------------------------------------------------------------------
# 寻找大疆 Livox SDK2 (必须先安装过 SDK2 才能编译驱动)
#---------------------------------------------------------------------------------------
find_library(LIVOX_LIDAR_SDK_LIBRARY liblivox_lidar_sdk_static.a /usr/local/lib)

if(NOT LIVOX_LIDAR_SDK_LIBRARY)
  message(FATAL_ERROR "Could not find liblivox_lidar_sdk_static.a. Please install Livox-SDK2 first!")
endif()

#---------------------------------------------------------------------------------------
# 构建节点
#---------------------------------------------------------------------------------------
add_executable(${PROJECT_NAME}_node "")

# 链接 PCL 定义
link_directories(${PCL_LIBRARY_DIRS})
add_definitions(${PCL_DEFINITIONS})

# 编译选项
target_compile_options(${PROJECT_NAME}_node PRIVATE $<$<CXX_COMPILER_ID:GNU>:-Wall>)

# 添加消息头文件依赖
add_dependencies(${PROJECT_NAME}_node ${PROJECT_NAME}_generate_messages_cpp)

# 源文件列表
target_sources(${PROJECT_NAME}_node
  PRIVATE
  src/driver_node.cpp
  src/lds.cpp
  src/lds_lidar.cpp
  src/lddc.cpp
  src/livox_ros_driver2.cpp
  src/comm/comm.cpp
  src/comm/ldq.cpp
  src/comm/semaphore.cpp
  src/comm/lidar_imu_data_queue.cpp
  src/comm/cache_index.cpp
  src/comm/pub_handler.cpp
  src/parse_cfg_file/parse_cfg_file.cpp
  src/parse_cfg_file/parse_livox_lidar_cfg.cpp
  src/call_back/lidar_common_callback.cpp
  src/call_back/livox_lidar_callback.cpp
)

# 包含目录
target_include_directories(${PROJECT_NAME}_node
  PUBLIC
  ${catkin_INCLUDE_DIRS}
  ${PCL_INCLUDE_DIRS}
  ${APR_INCLUDE_DIRS}
  3rdparty
  src
)

# 链接库
target_link_libraries(${PROJECT_NAME}_node
  ${LIVOX_LIDAR_SDK_LIBRARY}
  ${Boost_LIBRARY}
  ${catkin_LIBRARIES}
  ${PCL_LIBRARIES}
  ${APR_LIBRARIES}
)

#---------------------------------------------------------------------------------------
# 安装路径配置
#---------------------------------------------------------------------------------------
install(TARGETS ${PROJECT_NAME}_node
  ARCHIVE DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  LIBRARY DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  RUNTIME DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY launch_ROS1/
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/launch_ROS1
)
