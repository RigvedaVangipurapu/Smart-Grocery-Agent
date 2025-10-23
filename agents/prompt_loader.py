"""
Prompt Loader for Smart Grocery Memory Agent
===========================================
This module provides utilities for loading and managing system prompts from YAML files.
It centralizes prompt management and makes it easy to update prompts without code changes.
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class PromptLoader:
    """
    Utility class for loading and managing system prompts from YAML files.
    
    This class provides a centralized way to manage all system prompts used by
    the Smart Grocery Assistant, making it easy to update prompts without
    modifying the code.
    """
    
    def __init__(self, prompts_dir: Optional[str] = None):
        """
        Initialize the prompt loader with the prompts directory.
        
        Args:
            prompts_dir: Path to the prompts directory. If None, uses default location.
        """
        if prompts_dir is None:
            # Default to prompts directory relative to this file
            current_dir = Path(__file__).parent
            prompts_dir = current_dir / "prompts"
        
        self.prompts_dir = Path(prompts_dir)
        self._prompts_cache = {}
    
    def load_prompt(self, prompt_name: str) -> Dict[str, Any]:
        """
        Load a prompt configuration from a YAML file.
        
        Args:
            prompt_name: Name of the prompt file (without .yaml extension)
            
        Returns:
            Dictionary containing the prompt configuration
            
        Raises:
            FileNotFoundError: If the prompt file doesn't exist
            yaml.YAMLError: If the YAML file is malformed
        """
        # Check cache first
        if prompt_name in self._prompts_cache:
            return self._prompts_cache[prompt_name]
        
        # Load from file
        prompt_file = self.prompts_dir / f"{prompt_name}.yaml"
        
        if not prompt_file.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
        
        with open(prompt_file, 'r', encoding='utf-8') as f:
            prompt_config = yaml.safe_load(f)
        
        # Cache the loaded prompt
        self._prompts_cache[prompt_name] = prompt_config
        
        return prompt_config
    
    def get_system_template(self, prompt_name: str) -> str:
        """
        Get the system template for a specific prompt.
        
        Args:
            prompt_name: Name of the prompt file (without .yaml extension)
            
        Returns:
            System template string
        """
        prompt_config = self.load_prompt(prompt_name)
        return prompt_config.get('system_template', '')
    
    def get_human_template(self, prompt_name: str) -> str:
        """
        Get the human template for a specific prompt.
        
        Args:
            prompt_name: Name of the prompt file (without .yaml extension)
            
        Returns:
            Human template string
        """
        prompt_config = self.load_prompt(prompt_name)
        return prompt_config.get('human_template', '')
    
    def get_legacy_template(self, prompt_name: str) -> str:
        """
        Get the legacy template for a specific prompt (for direct Gemini integration).
        
        Args:
            prompt_name: Name of the prompt file (without .yaml extension)
            
        Returns:
            Legacy template string
        """
        prompt_config = self.load_prompt(prompt_name)
        return prompt_config.get('legacy_template', '')
    
    def format_legacy_prompt(self, prompt_name: str, **kwargs) -> str:
        """
        Format a legacy prompt with the provided parameters.
        
        Args:
            prompt_name: Name of the prompt file (without .yaml extension)
            **kwargs: Parameters to format into the prompt
            
        Returns:
            Formatted prompt string
        """
        template = self.get_legacy_template(prompt_name)
        return template.format(**kwargs)
    
    def list_available_prompts(self) -> list:
        """
        List all available prompt files in the prompts directory.
        
        Returns:
            List of prompt names (without .yaml extension)
        """
        if not self.prompts_dir.exists():
            return []
        
        yaml_files = list(self.prompts_dir.glob("*.yaml"))
        return [f.stem for f in yaml_files]
    
    def reload_prompts(self):
        """
        Clear the prompt cache and reload all prompts from files.
        
        This is useful when prompts are updated and you want to reload them
        without restarting the application.
        """
        self._prompts_cache.clear()


# Global prompt loader instance
# This provides a convenient way to access prompts throughout the application
prompt_loader = PromptLoader()


def get_prompt_loader() -> PromptLoader:
    """
    Get the global prompt loader instance.
    
    Returns:
        Global PromptLoader instance
    """
    return prompt_loader
