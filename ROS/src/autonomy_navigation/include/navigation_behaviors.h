#include "behaviortree_cpp/behavior_tree.h"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "nav2_msgs/action/navigate_to_pose.hpp"

#include <string>
#include <tf2/LinearMath/Quaternion.h>
#include <tf2_geometry_msgs/tf2_geometry_msgs.hpp>

using namespace BT;
//creating a action node class which is going to be called multiple times
class GoToPose : public BT::StatefulActionNode
{
    public:
        GoToPose(const std::string &name, const BT::NodeConfiguration &config, rclcpp::Node::SharedPtr node_ptr);

        //adding typedefs for easy access
        using NavigateToPose=nav2_msgs::action::NavigateToPose;
        using GoalHandleNav=rclcpp_action::ClientGoalHandle<NavigateToPose>;

        rclcpp::Node::SharedPtr node_ptr_;
        rclcpp_action::Client<NavigateToPose>::SharedPtr action_client_;
        bool done_flag;

        //method overwrites
        static BT::PortsList providedPorts();
        BT::NodeStatus onStart() override;
        BT::NodeStatus onRunning() override;
        void onHalted() override{};

        //action client callback
        void nav_to_pose_callback(const GoalHandleNav::WrappedResult &result);
};