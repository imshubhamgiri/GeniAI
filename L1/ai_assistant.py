from types import SimpleNamespace

from openai import OpenAI
import os
from Utilities.utilities import log
from dotenv import load_dotenv
import stream
from tools import TOOLS, run_tool

load_dotenv(override=True)

history=[]
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("API_KEY"),  # Replace with
)



def stream_chat(messages):

    stream = client.chat.completions.create(
        model=os.getenv("BASE_MODEL"),
        messages=messages,
        tools=TOOLS,
        stream=True,
    )
    printed=False
    full_response = ""
    calls = {}
        
    try: 
        for chunk in stream:
            delta = chunk.choices[0].delta
            text = delta.content
            if text:
                if not printed:
                    print("Assistant: ", end="", flush=True)
                    printed = True
                print(text, end="", flush=True)
                full_response += text

            for tc in delta.tool_calls or []:
                    obj = calls.setdefault(
                        tc.index,
                        SimpleNamespace(
                            id=None,
                            function=SimpleNamespace(name="", arguments=""),
                        ),
                    )
                    if tc.id:
                        obj.id = tc.id
                    if tc.function and tc.function.name:
                        obj.function.name += tc.function.name
                    if tc.function and tc.function.arguments:
                        obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls={}

    if printed:
            print()  # Move to a new line after the streamed response finishes

        # Convert dictionary {0: obj, 1: obj} into a sorted list [obj0, obj1]
    calls_list = [calls[idx] for idx in sorted(calls)]
    return full_response, calls_list



def build_tool_calls_payload(tool_calls):
    payload = []
    for tc in tool_calls:
        payload.append(
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
        )
    return payload



# MAX_STEPS = 5

# history = []
# while True:

#     user_input = input("User: ")

#     if user_input.lower() in ["exit", "quit" , "stop" , "bye"]:
#         print("Exiting...")
#         break

#     history.append({"role": "user", "content": user_input})


#     # Chained tool calling loop
#     for step in range(MAX_STEPS):
#         response = client.chat.completions.create(
#             model=os.getenv("BASE_MODEL"),
#             messages=history,
#             tools=TOOLS,
#             stream=True,
#         )

#         msg = response.choices[0].message

#         # If model does not request tool calls, finish turn
#         if not msg.tool_calls:
#             break

#         log(f"step {step + 1} tool calls: length {len(msg.tool_calls)}")

#         history.append(msg)

#         # Execute each requested tool call
#         for tool_call in msg.tool_calls:
#             result = run_tool(tool_call)

#             history.append({
#                 "role": "tool",
#                 "tool_call_id": tool_call.id,
#                 "content": str(result),
#             })

#     else:
#         fallback = "Sorry, I couldn't finish within the maximum number of steps."
#         history.append({"role": "assistant", "content": fallback})
#         print(f"\nAssistant: {fallback}")
#         continue

#     # Print and store the model's final answer
#     final_answer = msg.content or ""
#     history.append({"role": "assistant", "content": final_answer})
#     print(f"\nAssistant: {final_answer}")


while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ["exit", "quit"]:
        break

    history.append({"role": "user", "content": user_input})

    for steps in range(5):
        full_response, tool_calls = stream_chat(history)

        # If the LLM didn't ask for any tools, save its text reply to history and stop inner loop
        if not tool_calls:
            history.append({"role": "assistant", "content": full_response})
            break

        # If the LLM asked for tools, save its tool-call request to history first
        history.append(
            {
                "role": "assistant",
                "content": full_response,
                "tool_calls": build_tool_calls_payload(tool_calls),
            }
        )

        # Execute each stitched tool call and append results to history
        for tc in tool_calls:
            result = run_tool(tc)
            history.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(result),
                }
            )
    else:
        fallback = "Sorry, I couldn't finish within the maximum number of steps."
        history.append({"role": "assistant", "content": fallback})
        print(f"\nAssistant: {fallback}")
        continue






