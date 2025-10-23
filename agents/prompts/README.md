# System Prompts Directory

This directory contains all system prompts used by the Smart Grocery Assistant, organized in YAML files for easy management and updates.

## Structure

Each prompt file contains:
- `name`: The prompt identifier
- `description`: Brief description of the prompt's purpose
- `version`: Version number for tracking changes
- `system_template`: Template for LangChain system messages
- `human_template`: Template for LangChain human messages
- `legacy_template`: Template for direct Gemini integration

## Available Prompts

### `intent_classification.yaml`
Classifies user messages into predefined intent categories:
- purchase_recording
- shopping_list_add
- shopping_list_remove
- shopping_list_show
- purchase_history
- expiry_tracking
- store_context
- greeting
- help
- unknown

### `purchase_extraction.yaml`
Extracts structured purchase information from user messages:
- item name
- store location
- purchase date
- expiry date
- notes

### `shopping_extraction.yaml`
Extracts shopping list actions and items:
- action (add/remove)
- item names
- notes

### `response_generation.yaml`
Generates natural language responses to users based on context.

## Usage

The prompts are loaded using the `PromptLoader` class in `prompt_loader.py`:

```python
from agents.prompt_loader import get_prompt_loader

loader = get_prompt_loader()

# Get system template for LangChain
system_template = loader.get_system_template('intent_classification')

# Get legacy template for direct Gemini integration
legacy_template = loader.format_legacy_prompt('intent_classification', message="Hello")

# List all available prompts
available_prompts = loader.list_available_prompts()
```

## Updating Prompts

To update a prompt:
1. Edit the corresponding YAML file
2. The changes will be automatically loaded on next use
3. Use `loader.reload_prompts()` to force reload without restarting

## Benefits

- **Centralized Management**: All prompts in one location
- **Version Control**: Track changes to prompts over time
- **Easy Updates**: Modify prompts without code changes
- **Consistency**: Same prompts used across different integrations
- **Documentation**: Clear descriptions and structure for each prompt
