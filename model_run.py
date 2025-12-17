#!/usr/bin/env python3

import json
from llama_cpp import Llama
from pathlib import Path
from typing import Dict, List


class ROS2CodeGenerator:
    def __init__(self, model_path: str, config_path: str = "prompts_config.json"):
        """
        Initialize the ROS 2 code generator
        
        Args:
            model_path: Path to the GGUF model file
            config_path: Path to the prompts configuration JSON
        """
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        # Initialize LLM
        self.llm = Llama(
            model_path=model_path,
            n_ctx=8192,
            n_threads=6,
            n_gpu_layers=40,
            verbose=False
        )
        
        print("✓ ROS 2 Code Generator initialized")
        print(f"✓ Configuration loaded from {config_path}")
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt from config"""
        sys_config = self.config['system_prompt']
        
        prompt = f"{sys_config['role']}\n\n"
        prompt += "CRITICAL RULES:\n"
        for i, rule in enumerate(sys_config['critical_rules'], 1):
            prompt += f"{i}. {rule}\n"
        
        prompt += "\nRobot Configuration:\n"
        robot = sys_config['robot_config']
        prompt += f"- Robot: {robot['robot_name']}\n"
        prompt += f"- Planning group: \"{robot['planning_group']}\"\n"
        prompt += f"- End-effector: \"{robot['end_effector']}\"\n"
        prompt += f"- Base frame: \"{robot['base_frame']}\"\n"
        prompt += f"- Joints: {', '.join(robot['joints'])} ({robot['dof']} DOF)\n"
        
        prompt += "\nRequired imports:\n```python\n"
        prompt += "\n".join(sys_config['required_imports'])
        prompt += "\n```\n"
        
        prompt += "\nCode structure:\n"
        for item in sys_config['code_structure']:
            prompt += f"- {item}\n"
        
        return prompt
    
    def _load_examples(self) -> str:
        """Load few-shot examples"""
        examples_text = "\n\nFEW-SHOT EXAMPLES:\n"
        
        for example in self.config['few_shot_examples']:
            examples_text += f"\nEXAMPLE: {example['task']}\n"
            examples_text += f"User Request: \"{example['user_request']}\"\n"
            
            # Load template if file exists
            template_path = Path(example['code_template'])
            print(f"DEBUG: Looking for template at: {template_path}")  
            print(f"DEBUG: File exists: {template_path.exists()}")     
            
            if template_path.exists():
                with open(template_path, 'r') as f:
                    template_content = f.read()
                    print(f"DEBUG: Template length: {len(template_content)} chars") 
                    # Check if it has Vector3
                    if 'Vector3' in template_content:
                        print("DEBUG: ✓ Template contains Vector3")
                    else:
                        print("DEBUG: ✗ WARNING: Template missing Vector3!")
                        
                    examples_text += f"Code:\n```python\n{template_content}\n```\n"
            else:
                print(f"DEBUG: ✗ Template file not found!") 
        
        return examples_text
    
    def _get_task_requirements(self, task_type: str) -> str:
        """Get specific requirements for a task type"""
        if task_type in self.config['task_templates']:
            task = self.config['task_templates'][task_type]
            req_text = f"\nTask Type: {task['description']}\n"
            req_text += "Required Steps:\n"
            for i, step in enumerate(task['steps'], 1):
                req_text += f"{i}. {step}\n"
            return req_text
        return ""
    
    def generate_code(self, user_instruction: str, task_type: str = None) -> str:
        """
        Generate ROS 2 code based on user instruction
        
        Args:
            user_instruction: Natural language instruction
            task_type: Optional task type (pick_and_place, trajectory, etc.)
        
        Returns:
            Generated Python code
        """
        # Build full prompt
        full_prompt = self._build_system_prompt()
        full_prompt += self._load_examples()
        
        if task_type:
            full_prompt += self._get_task_requirements(task_type)
        
        full_prompt += f"\n\nUser Request: {user_instruction}\n\n"
        full_prompt += "Generate complete ROS 2 Python code with:\n"
        full_prompt += "1. Full class implementation\n"
        full_prompt += "2. All necessary imports\n"
        full_prompt += "3. Proper initialization and cleanup\n"
        full_prompt += "4. Error handling\n"
        full_prompt += "5. A main() function\n"
        full_prompt += "6. Comments explaining key steps\n\n"
        full_prompt += "Code:\n```python\n"
        
        # Get generation parameters from config
        gen_params = self.config['generation_params']
        
        # Generate code
        output = self.llm(
            full_prompt,
            max_tokens=gen_params['max_tokens'],
            temperature=gen_params['temperature'],
            top_p=gen_params['top_p'],
            repeat_penalty=gen_params['repeat_penalty'],
            stop=gen_params['stop_tokens']
        )
        
        return output["choices"][0]["text"]
    
    def save_generated_code(self, code: str, filename: str) -> None:
        """Save generated code to file"""
        output_path = Path("generated_code") / filename
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write("#!/usr/bin/env python3\n")
            f.write(code)
        
        print(f"✓ Code saved to {output_path}")


def main():
    # Initialize generator
    model_path = r".\models\qwen2.5-coder-7b-instruct-q4_k_m.gguf"
    generator = ROS2CodeGenerator(model_path)
    
    # Example usage
    print("\n" + "="*70)
    print("ROS 2 Code Generator - Interactive Mode")
    print("="*70)
    
    while True:
        print("\nAvailable task types:")
        for task_type in generator.config['task_templates'].keys():
            print(f"  - {task_type}")
        
        print("\nEnter your instruction (or 'quit' to exit):")
        instruction = input("> ")
        
        if instruction.lower() in ['quit', 'exit', 'q']:
            break
        
        print("\nTask type (or press Enter for general):")
        task_type = input("> ").strip()
        if not task_type:
            task_type = None
        
        print("\n Generating code...")
        code = generator.generate_code(instruction, task_type)
        
        print("\n" + "="*70)
        print("Generated Code:")
        print("="*70)
        print(code)
        
        # Ask to save
        save = input("\nSave this code? (y/n): ")
        if save.lower() == 'y':
            filename = input("Filename (e.g., pick_place.py): ")
            generator.save_generated_code(code, filename)


if __name__ == "__main__":
    main()