#include "autonomy_node.h"
#include <chrono.h>

using namespace std::chrono_literals;

const std::string bt_xml_dir = ament_index_cpp::get_package_share_directory("autonomy_navigation") + "/bt_xml";

AutonomyNode::AutonomyNode(const std::string &node_name) : Node(node_name)
{
    this->declare_parameter("location_file", "none");
    RCLCPP_INFO(this->get_logger(), "Init Done");
}

void AutonomyNode::setup()
{
    //initial BT setup
    create_behaviour_tree();
    //setting up the timer
    const auto time_period = 500ms;
    timer = this->create_wall_timer(time_period, std::bind(&AutonomyNode::update_behaviour_tree, this));
    
}

void AutonomyNode::create_behaviour_tree()
{
    //create the BT
    BT::BehaviorTreeFactory factory;
    BT::NodeBuilder builder = [](const std::string &name, const BT::NodeConfiguration &config) {
        return std::make_unique<GoToPose>(name, config, this->shared_from_this());
    };
    factory.registerBuilder<GoToPose>("GoToPose", builder);
    tree = factory.createTreeFromFile(bt_xml_dir, "/tree.xml");
    
}

void AutonomyNode::update_behaviour_tree()
{
    //tick the bt when asked
    BT::NodeStatus status = tree.tickRoot();
    if (status != BT::NodeStatus::RUNNING)
    {
        return;
    }
    else if(status != BT::NodeStatus::SUCCESS)
    {
        RCLCPP_INFO(this->get_logger(), "Finished Navigation");

    }
    else if(status != BT::NodeStatus::FAILURE)
    {
        RCLCPP_INFO(this->get_logger(), "Failed Navigation");
    }
    
}


int main(int argc, char *argv[])
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<AutonomyNode>("autonomy_node");
    //calling the setup node once to create the behavior tree and setup the timer initially
    node->setup();

    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}
