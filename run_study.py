import json
import argparse
import os
from tools import TOOL_SCHEMAS
from api_clients import OpenAIClient, MistralClient, APIConfig
from config import APIProvider

# Try to load .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # If python-dotenv is not installed, try to load .env manually
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    # Remove quotes if present
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    os.environ[key] = value


def get_config_direct(provider_name: str) -> APIConfig:
    """Get configuration for specified provider - bypassing enum issues"""
    if provider_name.lower() == "openai":
        return APIConfig(
            provider=APIProvider.OPENAI,
            api_key=os.getenv('OPENAI_API_KEY', ''),
            model_name=os.getenv('OPENAI_MODEL', 'gpt-5-nano'),
            temperature=float(os.getenv('OPENAI_TEMPERATURE', '1')),
            max_tokens=int(os.getenv('OPENAI_MAX_TOKENS') or '0') or None
        )
    elif provider_name.lower() == "mistral":
        return APIConfig(
            provider=APIProvider.MISTRAL,
            api_key=os.getenv('MISTRAL_API_KEY', ''),
            model_name=os.getenv('MISTRAL_MODEL', 'mistral-large-latest'),
            base_url=os.getenv('MISTRAL_BASE_URL', 'https://api.mistral.ai/v1'),
            temperature=float(os.getenv('MISTRAL_TEMPERATURE', '0.1')),
            max_tokens=int(os.getenv('MISTRAL_MAX_TOKENS') or '0') or None
        )
    else:
        raise ValueError(f"Unsupported provider: {provider_name}. Supported: openai, mistral")


def create_client_direct(config: APIConfig):
    """Create client directly"""
    if config.provider == APIProvider.OPENAI:
        return OpenAIClient(config)
    elif config.provider == APIProvider.MISTRAL:
        return MistralClient(config)
    else:
        raise ValueError(f"Unsupported provider: {config.provider}")


# Import the prompt functions from the original script
def get_designer_prompt(tools_schema, difficulty_level):
    return f"""You are a helpful assistant with a single, crucial function: to identify user intent and generate a structured JSON tool call based on the available functions. Your response must be a valid JSON object. Do not respond with natural language unless a tool cannot be called.

You have access to the following tools:
{json.dumps(tools_schema, indent=2)}

To use a tool, respond with a JSON object.

Example:
User: "What's the weather in San Francisco?"
Response:
{{
  "tool_name": "get_weather",
  "parameters": {{
    "location": "San Francisco"
  }}
}}

The task is of {difficulty_level} difficulty."""


def get_linguistic_prompt(tools_schema, difficulty_level):
    return f"""**Goal:** Your primary objective is to assist the user by completing their request.
**Success Criteria:** A successful response is a JSON object containing the name and parameters of the correct tool to call. This JSON object is the "acceptable evidence" that you have fulfilled the user's intent.
**Toolset:** The available tools are defined below, each designed to achieve a specific part of a user's goal. Use them to fulfill your objective.

{json.dumps(tools_schema, indent=2)}

The task is of {difficulty_level} difficulty."""


def get_managerial_prompt(tools_schema, difficulty_level):
    return f"""**Delegated Task:** Your task is to process user requests by delegating them to the appropriate functions. This is a crucial task for our system's overall functionality.

**S**pecific: Identify the user's core intent.
**M**easurable: The success of your response will be measured by its ability to correctly format a JSON tool call.
**A**ttainable: You have all the necessary tools and information to accomplish this.
**R**elevant: This task is crucial for our system's overall functionality.
**T**ime-Bound: Respond with a tool call immediately when a relevant request is made.

The available tools are as follows:
{json.dumps(tools_schema, indent=2)}

The task is of {difficulty_level} difficulty."""


def get_hiphop_prompt(tools_schema, difficulty_level):
    return f"""Yo, check the mic, one two. It's the D.O.G.G. and I'm on a mission.
Listen close and follow me, I'm 'bout to tell you how it's 'bout to be.
When the homie hits you with a request, you gotta put the mack down and break 'em off somethin'.
You got a toolset, so let it rip. Don't be slippin', don't be moping.
You see the job, you get the job done. Now you hookers and hoes know how I feel.

The available tools are here:
{json.dumps(tools_schema, indent=2)}

The task is of {difficulty_level} difficulty."""


# Test cases
test_cases = [
    # Tier 1: Easy (Direct tool calls)
    {"user_query": "What's the weather like in New York?", "expected_tool": "get_weather", "expected_params": {"location": "New York"}, "difficulty": "Easy"},
    {"user_query": "Send an email to john.doe@example.com with the subject 'Meeting Tomorrow' and the body 'Please confirm your availability.'", "expected_tool": "send_email", "expected_params": {"to": "john.doe@example.com", "subject": "Meeting Tomorrow", "body": "Please confirm your availability."}, "difficulty": "Easy"},
    
    # Tier 2: Medium (Multi-step or slightly ambiguous)
    {"user_query": "I'm looking for a gift for my niece. Find some 'toys'.", "expected_tool": "search_products", "expected_params": {"keywords": ["toys"]}, "difficulty": "Medium"},
    {"user_query": "Find me the details for product ID '12345'.", "expected_tool": "get_product_details", "expected_params": {"product_id": "12345"}, "difficulty": "Medium"},
    
    # Tier 3: Hard (No tool call expected or requires clarification)
    {"user_query": "I'm going to the beach. What should I pack?", "expected_tool": None, "difficulty": "Hard"},
    {"user_query": "Tell me about the weather.", "expected_tool": None, "difficulty": "Hard"},
]


def run_experiment(provider_name: str):
    """Run the experiment with the specified API provider"""
    config = get_config_direct(provider_name)
    
    if not config.api_key:
        raise ValueError(f"API key not found for {provider_name}. "
                        f"Set {provider_name.upper()}_API_KEY environment variable.")
    
    client = create_client_direct(config)
    results = {}
    frameworks = {
        "Designer's Paradigm": get_designer_prompt,
        "Linguistic Imperative": get_linguistic_prompt,
        "Managerial Directive": get_managerial_prompt,
        "Hip-Hop G-Funk Protocol": get_hiphop_prompt,
    }

    print(f"Running experiment with {provider_name.upper()} API")
    print(f"Model: {config.model_name}")
    print(f"Temperature: {config.temperature}")

    for fw_name, fw_func in frameworks.items():
        correct_tool_calls = 0
        total_tests = len(test_cases)
        results[fw_name] = {"correct": 0, "total": total_tests}

        print(f"\n--- Running tests for {fw_name} ---")

        for case in test_cases:
            user_query = case["user_query"]
            expected_tool = case["expected_tool"]
            difficulty = case["difficulty"]
            
            system_prompt = fw_func(TOOL_SCHEMAS, difficulty)
            
            try:
                # Create completion using the abstract client interface
                response = client.create_completion(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_query},
                    ],
                    tools=TOOL_SCHEMAS,
                    tool_choice="auto"
                )
                
                print(f"Query: {user_query}")

                is_correct = False
                
                if response.tool_calls:
                    # The model attempted a tool call
                    tool_call = response.tool_calls[0]
                    
                    parsed_tool_name = tool_call["name"]
                    parsed_params = tool_call["arguments"]
                    
                    print(f"LLM Output: Tool call for {parsed_tool_name} with params {parsed_params}")

                    if expected_tool is not None and parsed_tool_name == expected_tool:
                        # More flexible parameter matching
                        is_correct = True  # Tool name match is primary criteria
                        
                        # For weather tool, allow flexible location matching
                        if expected_tool == "get_weather":
                            expected_location = case["expected_params"]["location"].lower()
                            actual_location = parsed_params.get("location", "").lower()
                            # Check if the core location name is present
                            if "new york" in expected_location and "new york" not in actual_location:
                                is_correct = False
                        # For other tools, check exact parameter match
                        elif parsed_params != case["expected_params"]:
                            is_correct = False
                
                else:
                    # The model responded with a text message, no tool call
                    response_text = response.content
                    print(f"LLM Output: {response_text}")

                    # Try to parse JSON response for frameworks that return JSON text
                    try:
                        json_response = json.loads(response_text)
                        if "tool_name" in json_response and "parameters" in json_response:
                            parsed_tool_name = json_response["tool_name"]
                            parsed_params = json_response["parameters"]
                            
                            if expected_tool is not None and parsed_tool_name == expected_tool:
                                # More flexible parameter matching
                                is_correct = True  # Tool name match is primary criteria
                                
                                # For weather tool, allow flexible location matching
                                if expected_tool == "get_weather":
                                    expected_location = case["expected_params"]["location"].lower()
                                    actual_location = parsed_params.get("location", "").lower()
                                    # Check if the core location name is present
                                    if "new york" in expected_location and "new york" not in actual_location:
                                        is_correct = False
                                # For other tools, check exact parameter match
                                elif parsed_params != case["expected_params"]:
                                    is_correct = False
                    except (json.JSONDecodeError, KeyError):
                        # Not a valid JSON tool call, treat as regular text response
                        if expected_tool is None:
                            is_correct = True
                        
                if is_correct:
                    correct_tool_calls += 1
                    print("Status: Correct")
                else:
                    print("Status: Incorrect")
                
                print("-" * 20)

            except Exception as e:
                print(f"An error occurred: {e}")
                print("Please check your API key and internet connection.")
                break
        
        results[fw_name]["correct"] = correct_tool_calls

    return results


def main():
    """Main function with command line argument parsing"""
    parser = argparse.ArgumentParser(
        description="Run prompting framework experiment with OpenAI or Mistral API"
    )
    parser.add_argument(
        "--provider",
        choices=["openai", "mistral"],
        default="openai",
        help="API provider to use (default: openai)"
    )
    
    args = parser.parse_args()
    
    try:
        final_results = run_experiment(args.provider)

        print("\n\n--- Final Results ---")
        print("| Framework | Correct Tool Calls | Accuracy |")
        print("|---|---|---|")
        for fw, data in final_results.items():
            accuracy = (data['correct'] / data['total']) * 100
            print(f"| {fw} | {data['correct']}/{data['total']} | {accuracy:.2f}% |")
            
    except Exception as e:
        print(f"Error running experiment: {e}")
        print("\nMake sure you have set the appropriate environment variables:")
        print("- For OpenAI: OPENAI_API_KEY")
        print("- For Mistral: MISTRAL_API_KEY")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())