from datetime import datetime
import json

from Utilities.utilities import log


def get_current_time():

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current time",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time
}


def run_tool(tool_call):
    tool_name = tool_call.function.name
    tool_args = tool_call.function.arguments
    try:
        func_args = json.loads(tool_args or "{}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[tool_name]
        log(f"Executing tool call: {tool_name} with args: {func_args}")
        result = fn(**func_args)
    except Exception as e:
        result = f"Error while running {tool_name} : {e}"

    log(f"  ↪ Result: " + str(result))
    return result