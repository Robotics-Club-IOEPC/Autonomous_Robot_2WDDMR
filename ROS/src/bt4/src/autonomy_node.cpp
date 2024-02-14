#include "autonomy_node.h"

using namespace std::chrono_literals;

const std::string bt_xml_dir =
    ament_index_cpp::get_package_share_directory("tb3_autonomy") + "/bt_xml";

AutonomyNode::AutonomyNode(const std::string &nodeName) : Node(nodeName)
{
  this->declare_parameter("location_file","none");

  RCLCPP_INFO(get_logger(), "Init done");
}

void AutonomyNode::setup()
{
  RCLCPP_INFO(get_logger(), "Setting up");
  create_behavior_tree();
  RCLCPP_INFO(get_logger(), "BT created");

  const auto timer_period = 500ms;
  timer_ = this->create_wall_timer(
      timer_period,
      std::bind(&AutonomyNode::update_behavior_tree, this));

  rclcpp::spin(shared_from_this());
  rclcpp::shutdown();
}

//template to registerNodeType with custom third argument
template<typename NodeT>
void register_node(BT::BehaviorTreeFactory& factory, const std::string& name, rclcpp::Node::SharedPtr node_ptr) {
    BT::NodeBuilder builder = [=](const std::string &name, const BT::NodeConfiguration &config) {
        return std::make_unique<NodeT>(name, config, node_ptr);
    };
    factory.registerBuilder<NodeT>(name, builder);
}

void AutonomyNode::create_behavior_tree()
{
  BT::BehaviorTreeFactory factory;
  // register bt node

//   register_node<GoToPose>(factory, "GoToPose", shared_from_this());
  register_node<MarkerAvailable>(factory, "MarkerAvailable", shared_from_this());
  register_node<FindObject>(factory, "FindObject", shared_from_this());
  register_node<FindObjectPath>(factory, "FindObjectPath", shared_from_this());
  register_node<GripperOpen>(factory, "GripperOpen", shared_from_this());
  register_node<OpenGripper>(factory, "OpenGripper", shared_from_this());
   register_node<ObjectNear>(factory, "ObjectNear", shared_from_this());
   register_node<ApproachObject>(factory, "ApproachObject", shared_from_this());
   register_node<GripperClose>(factory, "GripperClose", shared_from_this());
    register_node<CloseGripper>(factory, "CloseGripper", shared_from_this());
    register_node<CornerAvailable>(factory, "CornerAvailable", shared_from_this());
    register_node<FindCorner>(factory, "FindCorner", shared_from_this());
    register_node<ApproachCorner>(factory, "ApproachCorner", shared_from_this());
    

  RCLCPP_INFO(get_logger(), bt_xml_dir.c_str());

  tree_ = factory.createTreeFromFile(bt_xml_dir + "/tree.xml");
  RCLCPP_INFO(get_logger(), "3");
}

void AutonomyNode::update_behavior_tree()
{
  BT::NodeStatus tree_status = tree_.tickRoot();

  if (tree_status == BT::NodeStatus::RUNNING)
  {
    return;
  }
  else if (tree_status == BT::NodeStatus::SUCCESS)
  {
    RCLCPP_INFO(this->get_logger(), "Finished Navigation");
  }
  else if (tree_status == BT::NodeStatus::FAILURE)
  {
    RCLCPP_INFO(this->get_logger(), "Navigation Failed");
    timer_->cancel();
  }
}

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<AutonomyNode>("autonomy_node");
  node->setup();

  return 0;
}

