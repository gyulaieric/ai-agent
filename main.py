import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python import run_python_file

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python import schema_run_python

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    verbose = False

    try:
        prompt = sys.argv[1]
        if len(sys.argv) > 2 and sys.argv[2] == "--verbose":
            verbose = True
    except:
        print('Usage: uv run main.py <"prompt"> [--flag]')
        sys.exit(1)

    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    system_prompt = """
        You are a helpful AI coding agent.

        When a user asks a question or makes a request, make a function call plan.
        You can perform the following operations:

        - List files and directories

        All paths you provide should be relative to the working directory.
        You do not need to specify the working directory in your function calls
        as it is automatically injected for security reasons.
    """

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python
        ]
    )

    for i in range(0, 19):
        print(i)
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                )
            )

            for candidate in response.candidates:
                messages.append(candidate.content)

            function_responses = []
            if response.function_calls:
                for function_call_part in response.function_calls:
                    function_call_result = call_function(function_call_part)
                    if not function_call_result.parts or not function_call_result.parts[0].function_response:
                        raise Exception("Expected response from function, but recieved none.")
                    
                    function_responses.append(function_call_result.parts[0])

                    if verbose:
                        print(f"-> {function_call_result.function_response.response}")

                if not function_responses:
                    raise Exception("no function responses generated, exiting.")


            messages.append(types.Content(role="user", parts=function_responses))

            if not response.function_calls and response.text:
                if verbose:
                    print(f"User prompt: {prompt}")
                    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
                else:
                    print(
                        response.text
                    )
                break

        except Exception as e:
            print(f"Error: {e}")
            break


def call_function(function_call_part, verbose=False):
    work_dir = "./calculator"
    function_name = function_call_part.name
    function_args = function_call_part.args

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file
    }

    if not function_name in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    
    function_result = function_map[function_name](work_dir, **function_args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

if __name__ == "__main__":
    main()
