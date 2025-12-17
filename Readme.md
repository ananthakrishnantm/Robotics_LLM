to crearte a new python env
conda create -n ros_sst_llm python=3.10

## Introduction:

The topic i chose for the internship is "LLM-Based Error Recovery and Re-Planning for Manipulation".

The main goal for this internship was to understand the architecture of ROS and setting up the simulation environment with Gazebo ignition, and then be able to generate the ROS script using LLM which was achieved, as teh simulation was working with the script. but further testing is required.

## Requirements

1. ROS 2 distribution: Humble Hawksbill
2. Ubuntu: 22.04 (Jammy)
3. Gazebo version: Fortress 6.17.0
4. This was done with [franka](https://github.com/frankarobotics/franka_ros2) v 3.1.1
5. qwen2.5-coder-7b-instruct-q4_k_m

Speech to text is done using vosk small model which is in sttt.py

prompt which i gave to the llm :Inspection task: Pick up an object at position x=0.4, y=0.1, z=0.15

## Setup:

1. Camera has been added to the fr3_sim_ws
2. The camera description is located in fr3_sim_description/robots/fr3
3. Further steps about setting up simulation with gazebo can be found in the readme inside fr3_sim_ws

LLM:
The LLM used for this project is qwen2.5.gguf. which has 7million parameters and is a smaller model which works with cpu and 16gb ram as minimum requirement.

Download the model from "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/tree/main"
Specific model downloaded : qwen2.5-coder-7b-instruct-q4_k_m.gguf

## Examples folder:

The folder contains example script that the LLM can use as context through prompting. The folder is accessed by the LLM through the promp_config.json file.

## Testing:

The testing of the script was done manually byt copying the code and pasting it in the fr3_control_ws workspace.

The code can be replaced inside the folder: fr3_control_ws\src\fr3_motion_planning\fr3_motion_planning\fr3_planner.py

## Execution:

In order to execute the script from llm

1. build the fr3_control_ws workspace : colcon build
2. source the workspace : source install/setup.bash
3. finally to run it : ros2 run fr3_motion_planning fr3_planner
