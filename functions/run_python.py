import os
import subprocess

from google.genai import types

schema_run_python = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to be ran by the python interpreter, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="The arguments that should be passed to the python interpreter when running the specified file.",
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    abs_work = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(working_directory, file_path))

    if not target.startswith(abs_work):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target):
        return f'Error: File "{file_path}" not found.'
    if not target.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        run = subprocess.run(["uv", "run", target], *args, timeout=30, capture_output=True, cwd=os.path.dirname(target), text=True)
    except Exception as e:
        return f"Error: executing Python file: {e}"

    if run.stdout == None and run.stderr == None:
        return "No output produced."

    return (f"STDOUT: {run.stdout}\n"
            + f"STDERR: {run.stderr}\n"
            + f"Process exited with code {run.returncode}") 