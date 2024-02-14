#include <rclcpp/rclcpp.hpp>
#include "behaviortree_cpp/bt_factory.h"
#include "autonomy_behaviors.h"
#include "ament_index_cpp/get_package_share_directory.hpp"

//autonomous node
class AutonomyNode : public rclcpp::Node
{
    public:
        explicit AutonomyNode(const std::string &node_name);
        void setup();
        void create_behaviour_tree();
        void update_behaviour_tree();

    private:
        rclcpp::TimerBase::SharedPtr timer_;
        BT::Tree tree;

};