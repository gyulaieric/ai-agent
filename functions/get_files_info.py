import os

def get_files_info(working_directory, directory="."):
    abs_work = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(working_directory, directory))

    if not target.startswith(abs_work):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target):
        return f'Error: "{directory}" is not a directory'
    
    result = ""
    try:
        for item in os.listdir(target):
            result += f"- {item}: file_size={os.path.getsize(target + '/' + item)} bytes, is_dir={os.path.isdir(target + '/' + item)}\n"
    except Exception as e:
        return f"Error: {e}"

    return result