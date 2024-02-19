#include "rclcpp/rclcpp.hpp"
#include "behaviortree_cpp_v3/behavior_tree.h"
#include "rclcpp_action/rclcpp_action.hpp"
#include "nav2_msgs/action/navigate_to_pose.hpp"
#include <tf2/LinearMath/Quaternion.h>
#include <tf2_geometry_msgs/tf2_geometry_msgs.hpp>
#include <visualization_msgs/msg/marker_array.hpp>
#include <visualization_msgs/msg/marker.hpp>
#include <std_msgs/msg/int8.hpp>
#include <nav_msgs/msg/path.hpp>
#include <std_msgs/msg/bool.hpp>
#include <std_msgs/msg/float32.hpp>
#include <geometry_msgs/msg/twist.hpp>
// class GoToPose : public BT::StatefulActionNode
// {
// public:
//     GoToPose(const std::string &name,
//              const BT::NodeConfiguration &config,
//              rclcpp::Node::SharedPtr node_ptr);

//     using NavigateToPose = nav2_msgs::action::NavigateToPose;
//     using GoalHandleNav = rclcpp_action::ClientGoalHandle<NavigateToPose>;

//     rclcpp::Node::SharedPtr node_ptr_;
//     rclcpp_action::Client<NavigateToPose>::SharedPtr action_client_ptr_;
//     bool done_flag_;

//     // Method overrides
//     BT::NodeStatus onStart() override;
//     BT::NodeStatus onRunning() override;
//     void onHalted() override{};

//     static BT::PortsList providedPorts();

//     // Action Client callback
//     void nav_to_pose_callback(const GoalHandleNav::WrappedResult &result);
// };

// check if the marker is available or not in rviz it will subscribe to an topic which will pass the marker status
class MarkerAvailable : public BT::ConditionNode
{
public:
    MarkerAvailable(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::ConditionNode(name, config), node_ptr_(node_ptr)
    {
        marker_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/object_available", 10, std::bind(&MarkerAvailable::markerCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr marker_subscriber_;
    bool marker_available_ = false;

    void markerCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        if (msg->data == true)
        {
            marker_available_ = true;
        }
    }

    BT::NodeStatus tick() override
    {
        return marker_available_ ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
    }
};

// since the marker isn't available so that it will come to this node and find the object by rotating the bot in 360 degree
class FindObject : public BT::StatefulActionNode
{
public:
    FindObject(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        // gets the camera data
        rotate_publisher_ = node_ptr_->create_publisher<std_msgs::msg::Int8>("/rotate_bot", 10);
        auto message = std_msgs::msg::Int8();
        message.data = 1;
        rotate_publisher_->publish(message);

        object_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/object_available", 10, std::bind(&FindObject::objectCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr object_subscriber_;
    rclcpp::Publisher<std_msgs::msg::Int8>::SharedPtr rotate_publisher_;
    bool object_found_ = false;

    void objectCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {

        if (msg->data == true)
        {
            object_found_ = true;
        }
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
        object_found_ = false;
    }

    BT::NodeStatus onRunning() override
    {
        return object_found_ ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
    }
};

class FindObjectPath : public BT::StatefulActionNode
{
public:
    FindObjectPath(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        pose_subscriber_ = node_ptr_->create_subscription<geometry_msgs::msg::Pose>(
            "/object_pose", 10, std::bind(&FindObjectPath::objectCallback, this, std::placeholders::_1));

        path_publisher_ = node_ptr_->create_publisher<nav_msgs::msg::Path>("/path", 10);
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<geometry_msgs::msg::Pose>::SharedPtr pose_subscriber_;
    rclcpp::Publisher<nav_msgs::msg::Path>::SharedPtr path_publisher_;
    geometry_msgs::msg::PoseStamped object_pose_;

    void objectCallback(const geometry_msgs::msg::Pose::SharedPtr msg)
    {
        // Update the object's pose
        object_pose_.pose = *msg;
    }

    BT::NodeStatus onRunning() override
    {
        nav_msgs::msg::Path path;
        path.poses.push_back(object_pose_);
        path_publisher_->publish(path);

        return BT::NodeStatus::SUCCESS;
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
    // You might want to stop the path finding here
    nav_msgs::msg::Path path;
    path_publisher_->publish(path); // Publish an empty path
    }
};

// checks whether the gripper is open or not
class GripperOpen : public BT::ConditionNode
{
public:
    GripperOpen(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::ConditionNode(name, config), node_ptr_(node_ptr)
    {
        gripper_state_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/gripper_state", 1, std::bind(&GripperOpen::gripperStateCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr gripper_state_subscriber_;
    bool gripper_open_ = false;

    void gripperStateCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the gripper's state
        gripper_open_ = msg->data;
    }

    BT::NodeStatus tick() override
    {
        return gripper_open_ ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
    }
};

class OpenGripper : public BT::StatefulActionNode
{
public:
    OpenGripper(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        gripper_state_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/gripper_state", 1, std::bind(&OpenGripper::gripperStateCallback, this, std::placeholders::_1));
        gripper_command_publisher_ = node_ptr_->create_publisher<std_msgs::msg::Int8>("/gripper_cmd", 10);
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr gripper_state_subscriber_;
    rclcpp::Publisher<std_msgs::msg::Int8>::SharedPtr gripper_command_publisher_;
    bool gripper_open_ = false;

    void gripperStateCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the gripper's state
        gripper_open_ = msg->data;
    }

    BT::NodeStatus onRunning() override
    {
        if (gripper_open_)
        {
            return BT::NodeStatus::SUCCESS;
        }
        else
        {
            // Command the gripper to open
            auto message = std_msgs::msg::Int8();
            message.data = 1;
            gripper_command_publisher_->publish(message);

            return BT::NodeStatus::RUNNING;
        }
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
    // You might want to stop the gripper action here
    auto message = std_msgs::msg::Int8();
    message.data = 0; // Stop the gripper
    gripper_command_publisher_->publish(message);
    }
};

// the ir checks for the object and if the object is near if not near returns failure
class ObjectNear : public BT::ConditionNode
{
public:
    ObjectNear(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::ConditionNode(name, config), node_ptr_(node_ptr)
    {
        ir_scan_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Float32>(
            "/ir_scan", 10, std::bind(&ObjectNear::irScanCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr ir_scan_subscriber_;
    float object_distance_ = std::numeric_limits<float>::infinity();

    void irScanCallback(const std_msgs::msg::Float32::SharedPtr msg)
    {
        // Update the object's distance
        object_distance_ = msg->data;
    }

    BT::NodeStatus tick() override
    {
        // Check if the object is near (within 1 meter)
        return object_distance_ <= 0.12 ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
    }
};

class ApproachObject : public BT::StatefulActionNode
{
public:
    ApproachObject(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        cmd_vel_publisher_ = node_ptr_->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_publisher_;

    BT::NodeStatus onRunning() override
    {
        // Command the robot to move forward
        geometry_msgs::msg::Twist cmd_vel;
        cmd_vel.linear.x = 0.5; // Replace with your actual speed
        cmd_vel_publisher_->publish(cmd_vel);

        return BT::NodeStatus::RUNNING;
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
    // You might want to stop the robot here
    geometry_msgs::msg::Twist cmd_vel;
    cmd_vel.linear.x = 0.0; // Stop the robot
    cmd_vel_publisher_->publish(cmd_vel);
    }

};

class GripperClose : public BT::ConditionNode
{
public:
    GripperClose(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::ConditionNode(name, config), node_ptr_(node_ptr)
    {
        gripper_state_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/gripper_state", 1, std::bind(&GripperClose::gripperStateCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr gripper_state_subscriber_;
    bool gripper_closed_ = true;

    void gripperStateCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the gripper's state
        gripper_closed_ = msg->data;
    }

    BT::NodeStatus tick() override
    {
        return gripper_closed_ ? BT::NodeStatus::FAILURE : BT::NodeStatus::SUCCESS;
    }
};

class CloseGripper : public BT::StatefulActionNode
{
public:
    CloseGripper(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        gripper_command_publisher_ = node_ptr_->create_publisher<std_msgs::msg::Int8>("/gripper_command", 10);
        gripper_command_subscriber = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/gripper_command", 10, std::bind(&CloseGripper::gripperCommandCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Publisher<std_msgs::msg::Int8>::SharedPtr gripper_command_publisher_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr gripper_command_subscriber;
    bool gripper_closed_ = true;

    void gripperCommandCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the gripper's state
        gripper_closed_ = msg->data;
    }
    BT::NodeStatus onRunning() override
    {
        if (!gripper_closed_)
        {
            return BT::NodeStatus::SUCCESS;
        }
        else
        {
            // Command the gripper to open
            auto message = std_msgs::msg::Int8();
            message.data = 0;
            gripper_command_publisher_->publish(message);

            return BT::NodeStatus::RUNNING;
        }
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
    // You might want to stop the gripper action here
    auto message = std_msgs::msg::Int8();
    message.data = 0; // Stop the gripper
    gripper_command_publisher_->publish(message);
    }
};

class CornerAvailable : public BT::ConditionNode
{
public:
    CornerAvailable(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::ConditionNode(name, config), node_ptr_(node_ptr)
    {
        corner_available_subscriber_ = node_ptr_->create_subscription<std_msgs::msg::Bool>(
            "/corner_available", 10, std::bind(&CornerAvailable::cornerAvailableCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr corner_available_subscriber_;
    bool corner_available_ = false;

    void cornerAvailableCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the corner's availability
        corner_available_ = msg->data;
    }

    BT::NodeStatus tick() override
    {
        return corner_available_ ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
    }
};

class FindCorner : public BT::StatefulActionNode
{
public:
    FindCorner(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
        : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
    {
        wall_following_command_publisher_ = node_ptr_->create_publisher < std_msgs::msg::Int8>("/corner_detection", 10);
        corner_available_subscriber_ = node_ptr->create_subscription<std_msgs::msg::Bool>(
            "/corner_available", 10, std::bind(&FindCorner::cornerAvailableCallback, this, std::placeholders::_1));
    }

private:
    rclcpp::Node::SharedPtr node_ptr_;
    rclcpp::Publisher<std_msgs::msg::Int8>::SharedPtr wall_following_command_publisher_;
    rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr corner_available_subscriber_;
    bool corner_available_ = false;

    void cornerAvailableCallback(const std_msgs::msg::Bool::SharedPtr msg)
    {
        // Update the corner's availability
        corner_available_ = msg->data;
    }

    BT::NodeStatus onRunning() override
    {
        if (corner_available_)
        {
            return BT::NodeStatus::SUCCESS;
        }
        else
        {
            auto message = std_msgs::msg::Int8();
            message.data = 1;
            wall_following_command_publisher_->publish(message);
            return BT::NodeStatus::RUNNING;
        }
        // Command the robot to start the wall following algorithm
    }
    BT::NodeStatus onStart() override
    {
    // provide an implementation
    return BT::NodeStatus::RUNNING;
    }

    void onHalted() override
    {
    // provide an implementation
    // You might want to stop the wall following algorithm here
    auto message = std_msgs::msg::Int8();
    message.data = 0; // Stop the wall following algorithm
    wall_following_command_publisher_->publish(message);
    }

};

// class ApproachCorner : public BT::StatefulActionNode
// {
// public:
//     ApproachCorner(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr)
//         : BT::StatefulActionNode(name, config), node_ptr_(node_ptr)
//     {
//         cmd_vel_publisher_ = node_ptr_->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
//     }

// private:
//     rclcpp::Node::SharedPtr node_ptr_;
//     rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_publisher_;

//     BT::NodeStatus onRunning() override
//     {
//         // Command the robot to move forward
//         geometry_msgs::msg::Twist cmd_vel;
//         cmd_vel.linear.x = 0.5; // Replace with your actual speed
//         cmd_vel_publisher_->publish(cmd_vel);

//         return BT::NodeStatus::RUNNING;
//     }
// };