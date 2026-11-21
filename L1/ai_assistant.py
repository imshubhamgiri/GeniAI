import json

from openai import OpenAI
import os
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP

load_dotenv(override=True)


client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("API_KEY"),  # Replace with
)


history = []
while True:

    user_input = input("User: ")

    history.append({"role": "user", "content": user_input})


    response = client.chat.completions.create(
        model=os.getenv("BASE_MODEL"),
        messages=history,
        tools=TOOLS
    )
   
    msg = response.choices[0].message

    if msg.tool_calls:
        history.append(msg)
        for tool_call in msg.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments or "{}")
            tool_function = FUNCTION_NAME_TO_FUNCTION_MAP.get(tool_name)
            tool_result = tool_function(**tool_args)
            history.append({
                "role": "tool", 
                "tool_call_id": tool_call.id,
                "content": str(tool_result)
                })
            
        
        response = client.chat.completions.create(
        model=os.getenv("BASE_MODEL"),
        messages=history,
        tools=TOOLS
        )

        msg = response.choices[0].message


    history.append({"role": "assistant", "content": msg.content})

    print("Ai:", msg.content)







