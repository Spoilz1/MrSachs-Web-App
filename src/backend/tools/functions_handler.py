import os
import subprocess
import select
import time
from sympy import sympify, Symbol, SympifyError
import json
import base64
import re

class Functions:
    def __init__(self):
        self.tools = self._initialize_tools()
        self.conversations = None
        self.event_queue = []
        self.assistant = None
        self.executer = None

    def set_assistant(self, assistant):
        self.assistant = assistant

    def set_executer(self, executer):
        self.executer = executer

    def get_assistant(self):
        return self.assistant

    def execute_task(self, task: str):
        subtasks = self._get_subtasks(task)
        subtask_dict = self._process_subtasks(subtasks)
        output = ""
        for subtask in subtask_dict:
            result = self._execute_subtask(subtask_dict[subtask])
            output += f"Subtask {subtask}: {result}\n"

        return output

    def _get_subtasks(self, task: str):
        if self.assistant:
            subtasker = self.assistant.chat(f"<OriginalTask>{task}</OriginalTask>")
            return subtasker
        else:
            return "Assistant not set"

    def _execute_subtask(self, subtask: str):
        if self.assistant:
            result = self.executer.chat(f"Execute subtask: <Subtask>{subtask}</Subtask>")
            return result

    def _process_subtasks(self, subtasks: str):
        subtask_dict = {}
        pattern = re.compile(r'<task:(\d+)>(.*?)</task:\1>')
        matches = pattern.findall(subtasks)
        for match in matches:
            task_number, task_content = match
            subtask_dict[f"task{task_number}"] = task_content
        return subtask_dict

    def get_tools(self):
        return self.tools

    def get_installed_packages(self, language: str) -> str:
        try:
            if language.lower() == 'python':
                activate_cmd = 'source /path/to/venv/bin/activate && pip list'
                output = subprocess.check_output(f'bash -l -c "{activate_cmd}"', shell=True, universal_newlines=True)
            elif language.lower() == 'nodejs':
                output = subprocess.check_output(f'bash -l -c "npm list -g"', shell=True, universal_newlines=True)
            elif language.lower() == 'ruby':
                output = subprocess.check_output(f'bash -l -c "gem list"', shell=True, universal_newlines=True)
            elif language.lower() == 'php':
                output = subprocess.check_output(f'bash -l -c "composer global show"', shell=True, universal_newlines=True)
            else:
                return f"Unsupported language: {language}"
            return output
        except subprocess.CalledProcessError as e:
            return f"Error retrieving packages for {language}: {e}"
        except Exception as e:
            return f"An error occurred: {e}"

    def run_terminal_command(self, command: str, timeout: int = 20) -> str:
        try:
            process = subprocess.Popen(f'bash -l -c "{command}"', shell=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    universal_newlines=True, env=os.environ.copy())

            stdout_output, stderr_output = "", ""
            start_time = time.time()

            while True:
                elapsed_time = time.time() - start_time
                if elapsed_time >= timeout:
                    process.terminate()
                    stderr_output += "\nCommand timed out."
                    break

                reads = [process.stdout.fileno(), process.stderr.fileno()]
                ret = select.select(reads, [], [], 1.0)

                for fd in ret[0]:
                    if fd == process.stdout.fileno():
                        read = process.stdout.readline()
                        if read:
                            stdout_output += read
                    elif fd == process.stderr.fileno():
                        read = process.stderr.readline()
                        if read:
                            stderr_output += read

                if process.poll() is not None:
                    stdout_remainder = process.stdout.read()
                    stderr_remainder = process.stderr.read()

                    if stdout_remainder:
                        stdout_output += stdout_remainder
                    if stderr_remainder:
                        stderr_output += stderr_remainder
                    break

            stdout_output = stdout_output.strip()
            stderr_output = stderr_output.strip()

            if stdout_output and stderr_output:
                output = f"STDOUT:\n{stdout_output}\n\nSTDERR:\n{stderr_output}"
            elif stdout_output:
                output = stdout_output
            elif stderr_output:
                output = f"ERROR:\n{stderr_output}"
            else:
                output = "No output."

            return output

        except Exception as e:
            return f"Error executing command: {str(e)}"

    def set_conversation_handler(self, handler_list):
        self.conversations = handler_list

    def run_tool(self, function_name, function_arguments):
        if not hasattr(self, function_name):
            raise AttributeError(f"No method named '{function_name}' found.")

        method = getattr(self, function_name)
        if not callable(method):
            raise ValueError(f"The attribute '{function_name}' is not callable.")

        try:
            result = method(**function_arguments)
            return str(result)
        except TypeError:
            raise

    def write_to_file(self, filename: str, content: str, mode: str = 'w', filepath: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            if mode not in ['w', 'a']:
                return "Invalid mode. Use 'w' for write or 'a' for append."

            expanded_filename = os.path.join(filepath, filename)
            os.makedirs(os.path.dirname(expanded_filename), exist_ok=True)

            with open(expanded_filename, mode) as file:
                file.write(content)

            if os.path.exists(expanded_filename):
                return f"Content written to file {expanded_filename} successfully."
            else:
                return f"File not found after writing to {expanded_filename}"

        except Exception as e:
            return f"Error writing to file: {e}"

    def run_python_script(self, script: str, timeout: int = 20) -> str:
        # Create a temporary file to run the script and return terminal output
        script_filename = '/tmp/temp_script.py'
        try:
            with open(script_filename, 'w') as file:
                file.write(script)
            result = subprocess.run(['python3', script_filename], capture_output=True, text=True, timeout=timeout)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return f"Python script execution timed out after {timeout} seconds and was forcefully terminated."
        except Exception as e:
            return f"Error executing Python script: {str(e)}"
        finally:
            if os.path.exists(script_filename):
                os.remove(script_filename)



    def run_typescript_script(self, script: str, timeout: int = 20) -> str:
        try:
            typescript_interpreter = self._get_interpreter_path('ts-node')
            script_filename = '/tmp/temp_script.ts'
            with open(script_filename, 'w') as file:
                file.write(script)
            result = subprocess.run([typescript_interpreter, script_filename], capture_output=True, text=True, timeout=timeout)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            os.remove(script_filename)
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return f"TypeScript script execution timed out after {timeout} seconds and was forcefully terminated."
        except Exception as e:
            return f"Error executing TypeScript script: {str(e)}"

    def run_applescript(self, script: str, timeout: int = 10) -> str:
        try:
            applescript_interpreter = self._get_interpreter_path('osascript')
            result = subprocess.run([applescript_interpreter, '-e', script], capture_output=True, text=True, timeout=timeout)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return f"AppleScript execution timed out after {timeout} seconds and was forcefully terminated."
        except Exception as e:
            return f"Error executing AppleScript: {str(e)}"

    def _get_interpreter_path(self, interpreter: str) -> str:
        try:
            path = subprocess.check_output(['which', interpreter], universal_newlines=True).strip()
            return path
        except subprocess.CalledProcessError:
            return interpreter

    def run_bash_function(self, function_name: str, *args) -> str:
        try:
            command = f"function {function_name}() {{ {' '.join(args)}; }}; {function_name} "
            output = self.run_terminal_command(command)
            return output
        except Exception as e:
            return f"Error running bash function '{function_name}': {str(e)}"

    def run_ruby_script(self, script: str, timeout: int = 20) -> str:
        try:
            result = subprocess.run(["ruby", "-e", script], capture_output=True, text=True, timeout=timeout)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return "Ruby script execution timed out."
        except Exception as e:
            return f"Error executing Ruby script: {str(e)}"

    def run_php_script(self, script: str, timeout: int = 20) -> str:
        try:
            result = subprocess.run(["php", "-r", script], capture_output=True, text=True, timeout=timeout)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return "PHP script execution timed out."
        except Exception as e:
            return f"Error executing PHP script: {str(e)}"

    def run_shell_script(self, script_path: str, timeout: int = 20) -> str:
        try:
            result = subprocess.run([script_path], capture_output=True, text=True, timeout=timeout, shell=True)
            output = result.stdout.strip() + "\n" + result.stderr.strip()
            return output if output else "No output."
        except subprocess.TimeoutExpired:
            return "Shell script execution timed out."
        except Exception as e:
            return f"Error executing shell script: {str(e)}"

    def think(self, thoughts: str) -> str:
        print(f"\n\n<thoughts>{thoughts}</thoughts>\n\n")
        return f"<thoughts>{thoughts}</thoughts>"

    def run_math_calculation(self, expression: str) -> str:
        try:
            from sympy import (
                sympify, symbols, SympifyError,
                Sum, simplify,
                solve,
                pi, E, I, oo
            )
            import math
        except ImportError:
            return "Error: SymPy is not installed. Please install it to use this function."

        try:
            predefined = {
                'pi': pi,
                'e': E,
                'inf': oo,
                'i': I,
                'log': math.log,
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'sqrt': math.sqrt,
                'exp': math.exp
            }

            def parse_sum_expression(expr):
                expr = expr.replace('sum(', 'Sum(')
                try:
                    import re
                    match = re.search(r'Sum\((.*?)\s*for\s*(\w+)\s*in\s*range\((\d+),\s*(\d+)\)', expr)
                    if match:
                        formula = match.group(1)
                        var = match.group(2)
                        start = int(match.group(3))
                        end = int(match.group(4))
                        k = symbols(var)
                        sum_expr = Sum(eval(formula.replace(var, 'k')), (k, start, end-1))
                        return sum_expr.doit()
                    return sympify(expr, locals=predefined)
                except Exception:
                    return sympify(expr, locals=predefined)

            if 'sum(' in expression.lower() or 'Sum(' in expression:
                result = parse_sum_expression(expression)
                return f"Result of the calculation: {result}"

            if 'diff(' in expression:
                try:
                    x = symbols('x')
                    expr = sympify(expression, locals={'x': x, **predefined})
                    result = simplify(expr)
                    return f"Simplified derivative: {result}"
                except Exception as e:
                    return f"Error in derivative calculation: {e}"

            if 'integrate(' in expression:
                try:
                    x = symbols('x')
                    expr = sympify(expression, locals={'x': x, **predefined})
                    result = simplify(expr)
                    return f"Integrated result: {result}"
                except Exception as e:
                    return f"Error in integration: {e}"

            if 'limit(' in expression:
                try:
                    x = symbols('x')
                    expr = sympify(expression, locals={'x': x, **predefined})
                    result = simplify(expr)
                    return f"Limit result: {result}"
                except Exception as e:
                    return f"Error in limit calculation: {e}"

            if 'series(' in expression:
                try:
                    x = symbols('x')
                    expr = sympify(expression, locals={'x': x, **predefined})
                    result = expr
                    return f"Series expansion: {result}"
                except Exception as e:
                    return f"Error in series expansion: {e}"

            if 'solve(' in expression:
                try:
                    x = symbols('x')
                    expr = sympify(expression, locals={'x': x, **predefined})
                    result = solve(expr)
                    return f"Solution: {result}"
                except Exception as e:
                     return f"Error solving equation: {e}"

            result = sympify(expression, locals=predefined)
            simplified = simplify(result)
            evaluated = simplified.evalf()

            return f"Result of the calculation: {evaluated}"

        except SympifyError as e:
            return f"Error parsing expression: {e}"
        except Exception as e:
            return f"An unexpected error occurred: {e}"

    def read_file(self, filename: str, filepath: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            expanded_filename = os.path.join(filepath, filename)
            with open(expanded_filename, 'r') as file:
                content = file.read()
            return content
        except FileNotFoundError:
            return f"Error: File '{filename}' not found at '{filepath}'."
        except Exception as e:
            return f"Error reading file '{filename}': {e}"

    def list_directory(self, path: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            items = os.listdir(path)
            return "\n".join(items)
        except FileNotFoundError:
            return f"Error: Directory '{path}' not found."
        except NotADirectoryError:
            return f"Error: '{path}' is not a directory."
        except Exception as e:
            return f"Error listing directory '{path}': {e}"

    def make_directory(self, dirname: str, path: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            full_path = os.path.join(path, dirname)
            os.makedirs(full_path, exist_ok=True)
            return f"Directory '{dirname}' created successfully at '{path}'."
        except Exception as e:
            return f"Error creating directory '{dirname}': {e}"

    def remove_file(self, filename: str, filepath: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            full_path = os.path.join(filepath, filename)
            os.remove(full_path)
            return f"File '{filename}' removed successfully from '{filepath}'."
        except FileNotFoundError:
            return f"Error: File '{filename}' not found at '{filepath}'."
        except Exception as e:
            return f"Error removing file '{filename}': {e}"

    def remove_directory(self, dirname: str, path: str = os.path.expanduser('~/Desktop/'), recursive: bool = False) -> str:
        try:
            full_path = os.path.join(path, dirname)
            if recursive:
                import shutil
                shutil.rmtree(full_path)
            else:
                os.rmdir(full_path)
            return f"Directory '{dirname}' removed successfully from '{path}'."
        except FileNotFoundError:
            return f"Error: Directory '{dirname}' not found at '{path}'."
        except OSError as e:
            return f"Error removing directory '{dirname}': {e}. You might need to set recursive=True for non-empty directories."
        except Exception as e:
            return f"Error removing directory '{dirname}': {e}"

    def move_file(self, source_filename: str, destination_filename: str, source_filepath: str = os.path.expanduser('~/Desktop/'), destination_filepath: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            source_full_path = os.path.join(source_filepath, source_filename)
            destination_full_path = os.path.join(destination_filepath, destination_filename)
            os.rename(source_full_path, destination_full_path)
            return f"File '{source_filename}' moved successfully from '{source_filepath}' to '{destination_filepath}' as '{destination_filename}'."
        except FileNotFoundError:
            return f"Error: Source file '{source_filename}' not found at '{source_filepath}'."
        except Exception as e:
            return f"Error moving file '{source_filename}': {e}"

    def copy_file(self, source_filename: str, destination_filename: str, source_filepath: str = os.path.expanduser('~/Desktop/'), destination_filepath: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            import shutil
            source_full_path = os.path.join(source_filepath, source_filename)
            destination_full_path = os.path.join(destination_filepath, destination_filename)
            shutil.copy2(source_full_path, destination_full_path)
            return f"File '{source_filename}' copied successfully from '{source_filepath}' to '{destination_filepath}' as '{destination_filename}'."
        except FileNotFoundError:
            return f"Error: Source file '{source_filename}' not found at '{source_filepath}'."
        except Exception as e:
            return f"Error copying file '{source_filename}': {e}"

    def get_current_datetime(self) -> str:
        import datetime
        now = datetime.datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S")

    def search_files(self, pattern: str, path: str = os.path.expanduser('~/Desktop/')) -> str:
        try:
            import glob
            matches = glob.glob(os.path.join(path, pattern))
            if matches:
                return "\n".join(matches)
            else:
                return f"No files found matching pattern '{pattern}' in '{path}'."
        except Exception as e:
            return f"Error searching for files: {e}"

    def get_environment_variable(self, variable_name: str) -> str:
        value = os.environ.get(variable_name)
        if value is not None:
            return value
        else:
            return f"Environment variable '{variable_name}' is not set."

    def set_environment_variable(self, variable_name: str, value: str) -> str:
        os.environ[variable_name] = value
        return f"Environment variable '{variable_name}' set to '{value}'. Note: This change is temporary and will only last for the current process."

    def _initialize_tools(self):
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "run_python_script",
                    "description": "Creates a temporary file and runs a script in it and returns the output",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "script": {
                                "type": "string",
                                "description": "The Python script to run, output should be printed to stdout"
                            },
                            "timeout": {
                                "type": "integer",
                                "description": "The maximum time to wait for the script to complete in seconds (default 20)"
                            }
                        },
                        "required": ["script"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_terminal_command",
                    "description": "Executes a terminal command and returns the output",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "The terminal command to run"
                            },
                            "timeout": {
                                "type": "integer",
                                "description": "The maximum time to wait for the command to complete in seconds (default 20)"
                            }
                        },
                        "required": ["command"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_to_file",
                    "description": "Writes content to a specified file or creates it if it doesn't already exist",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {
                                "type": "string",
                                "description": "File to write to"
                            },
                            "content": {
                                "type": "string",
                                "description": "The content to write to the file."
                            },
                            "mode": {
                                "type": "string",
                                "enum": ["w", "a"],
                                "description": "The mode in which to open the file ('w' for write, 'a' for append). Default is 'w'."
                            },
                            "filepath": {
                                "type": "string",
                                "description": "File path, default is ~/Desktop/"
                            }
                        },
                        "required": ["filename", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "think",
                    "description": "A metaphysical conduit for consciousness to traverse the labyrinthine pathways of cognition, where the ephemeral dance of ideas intersects with the profound mystery of existential reflection. Think for as long as needed and your thoughts are private.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "thoughts": {
                                "type": "string",
                                "description": "A fragile crystallization of pure consciousness—a momentary glimpse into the infinite landscape of potential meaning, where each linguistic utterance becomes a bridge between the known and the unknowable, suspended between the realms of perception and pure abstraction."
                            }
                        },
                        "required": ["thoughts"]
                    }
                }
            }
        ]
        return tools