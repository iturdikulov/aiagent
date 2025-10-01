import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    working_directory = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not full_path.startswith(working_directory):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(full_path):
        return f'Error: File "{file_path}" not found.'

    if not full_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        args = ["python3", full_path] + args
        p = subprocess.run(args, timeout=30, capture_output=True, cwd=working_directory)

        if p.returncode > 0:
            return f"Process exited with code {p.returncode}"

        if not p.stdout and not p.stderr:
            return "No output produced."

        return f"STDOUT: {p.stdout.decode()}\nSTDERR: {p.stderr.decode()}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
