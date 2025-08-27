import os
import subprocess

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