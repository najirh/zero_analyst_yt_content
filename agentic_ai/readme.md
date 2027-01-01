# Assistant AI

## A Beginner-Friendly Guide to Your First Tool-Using AI Agent

**Project:** `assistant_ai`\
**Agent:** Daily Task Assistant\
**Language:** Python\
**Local model runtime:** Ollama\
**Model:** `qwen2.5:3b`\
**Interface:** Terminal / Command Line\
**Task storage:** JSON file (`tasks.json`)

------------------------------------------------------------------------

## 1. What is Assistant AI?

`assistant_ai` is a simple AI-powered daily task assistant built with
Python and a locally running language model.

You can interact with it through your terminal using ordinary language.
For example:

-   "Add a task to finish my Power BI dashboard with high priority."
-   "Show me all my tasks."
-   "Mark task 3 as completed."
-   "How many tasks are pending?"
-   "What time is it?"

The model interprets your request and chooses an available Python tool.
Python then validates and executes that tool. The result is sent back to
the model, which turns it into a conversational response.

The important idea is that **the language model does not directly
execute Python code or modify your task file**. Python executes the
approved functions.

------------------------------------------------------------------------

## 2. What can the agent do?

Assistant AI has six Python tools and one special control option.

  -----------------------------------------------------------------------
  Tool                    Purpose                 Example request
  ----------------------- ----------------------- -----------------------
  `get_current_time`      Returns the computer's  "What time is it?"
                          current date and time   

  `add_task`              Creates a task          "Add a task to study
                                                  SQL."

  `list_tasks`            Returns all saved tasks "Show my tasks."

  `update_task`           Changes a task          "Mark task 2
                          description, priority,  completed."
                          or status               

  `delete_task`           Deletes one task by ID  "Delete task 4."

  `get_task_summary`      Returns task totals and "Give me a task
                          status counts           summary."

  `none`                  Tells the agent that no Used internally by the
                          more tool execution is  model
                          needed                  
  -----------------------------------------------------------------------

### Task fields

Every task is stored with four fields:

  Field        Description              Example
  ------------ ------------------------ -----------------------------
  `id`         Unique task identifier   `1`
  `task`       Task description         `Finish Power BI dashboard`
  `priority`   Importance level         `High`, `Medium`, `Low`
  `status`     Current state            `Pending`, `Completed`

New tasks default to `Medium` priority if no priority is supplied, and
every new task starts as `Pending`.

### Supported updates

`update_task` can:

-   Rename a task.
-   Change its priority to `High`, `Medium`, or `Low`.
-   Change its status to `Pending` or `Completed`.

The function requires a task ID and at least one field to update.

`delete_task` deletes one task at a time. Bulk deletion is not part of
this version.

------------------------------------------------------------------------

## 3. Technology used

### Python

Python runs the application, stores task data, validates model
decisions, and executes tools.

### Ollama

[Ollama](https://ollama.com/) runs the language model locally on your
computer. The agent sends requests to Ollama's local HTTP API.

### Qwen 2.5 3B

`qwen2.5:3b` is the language model used by this project. It interprets
the user's request, chooses a tool, and generates the final response.

### Requests

The Python `requests` package sends HTTP requests from the application
to Ollama.

### JSON

JSON has two roles in this project:

1.  `tasks.json` stores task data between application runs.
2.  The model returns structured JSON describing which tool it wants to
    use and what arguments it wants to pass.

No LangChain, vector database, cloud model API, or paid API is required
for this version.

------------------------------------------------------------------------

## 4. How the agent works

The overall flow is:

``` text
User enters a request
        |
        v
Python receives the request
        |
        v
Conversation history + current request
        |
        v
Ollama / Qwen selects a tool
        |
        v
Python validates the tool and arguments
        |
        v
Python executes the selected function
        |
        v
Tool result is saved in the scratchpad
        |
        v
Is another tool required?
        |
   Yes  |  No
    |   |   |
    v   |   v
Ask Qwen again   Generate final response
    |                |
    +----------------+
                     |
                     v
                Show response
```

The agent can perform more than one tool step for a single request. For
example, to find a task and complete it, it can first retrieve the task
list and then call `update_task` with the relevant ID.

The loop is limited by `MAX_ITERATIONS`, currently set to `3`, to
prevent unlimited tool-selection cycles.

### The five important parts

1.  **User request:** The natural-language instruction entered in the
    terminal.
2.  **LLM decision:** Qwen returns a structured tool name and arguments.
3.  **Python execution:** Python checks the request and runs the
    matching function.
4.  **Scratchpad:** Stores tool execution results for the current user
    request.
5.  **Final response:** Qwen uses the actual execution results to
    formulate a reply.

------------------------------------------------------------------------

## 5. Understanding the project files

A simple project layout is:

``` text
assistant_ai/
│
├── .venv/
│   └── Python virtual environment
│
├── main.py
│   └── Main application and agent logic
│
├── tasks.json
│   └── Persistent task data
│
└── README.md
    └── Project documentation
```

`tasks.json` is created when the application saves its first task. If it
does not exist when the application starts, the agent loads an empty
task list.

Keep `main.py` and `tasks.json` in the same working directory when
running the application, because the current code uses a relative file
path.

------------------------------------------------------------------------

## 6. Setup requirements

Install the following:

-   Python 3.11 or a compatible Python version.
-   Ollama.
-   The `qwen2.5:3b` model.
-   VS Code or another code editor (optional).

### Step 1: Create the project folder

``` bash
mkdir assistant_ai
cd assistant_ai
```

### Step 2: Create a virtual environment

**macOS / Linux**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows --- Command Prompt**

``` cmd
py -3.11 -m venv .venv
.venv\Scripts\activate
```

**Windows --- PowerShell**

``` powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

When activated, your terminal should show `(.venv)`.

### Step 3: Install Requests

``` bash
python -m pip install requests
```

### Step 4: Install and start Ollama

Download and install Ollama from:

https://ollama.com/

Pull the model:

``` bash
ollama pull qwen2.5:3b
```

Check that the model is available:

``` bash
ollama list
```

Run a quick model test:

``` bash
ollama run qwen2.5:3b
```

Type a question to test it. Use `Ctrl+D` on macOS/Linux or `Ctrl+Z`,
then Enter, on Windows to exit the interactive model session.

Ollama must be running while Assistant AI is in use. On most desktop
installations, the Ollama application runs its local service
automatically.

### Step 5: Add the application code

Save the agent code as:

``` text
main.py
```

The application uses the local Ollama endpoint:

``` text
http://localhost:11434/api/generate
```

### Step 6: Run the agent

``` bash
python main.py
```

To leave the application, enter:

``` text
exit
```

You can also use `quit` or `stop`.

------------------------------------------------------------------------

## 7. Understanding the code

The code in `main.py` is divided into sections. The following guide
explains what each section is responsible for.

### Section 1 --- Imports and configuration

``` python
import requests
import json
from datetime import datetime

MAX_ITERATIONS = 3
MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"
```

-   `requests` communicates with Ollama.
-   `json` reads and writes JSON data.
-   `datetime` provides the current date and time.
-   `MAX_ITERATIONS` limits the number of tool-selection cycles for one
    request.
-   `MODEL` identifies the model used by the agent.
-   `OLLAMA_URL` is the local Ollama API endpoint.

### Section 2 --- Task storage

The `load_tasks()` function reads tasks from `tasks.json`.

The `save_tasks()` function writes the current task list to the file.

``` python
tasks = load_tasks()
```

This loads the saved tasks when the application starts.

**Persistent data:** Tasks remain available after restarting the
application because they are stored in `tasks.json`.

### Section 3 --- Custom tools

Each tool is an ordinary Python function.

For example:

``` python
def list_tasks():
    return tasks
```

The `add_task()` function validates and creates a task. `update_task()`
validates changes before applying them. `delete_task()` removes a task
by ID.

The validation rules protect the task data:

-   Task descriptions cannot be empty.
-   Priority must be `High`, `Medium`, or `Low`.
-   Status must be `Pending` or `Completed`.
-   A task ID must exist before an update or deletion.
-   An update must include at least one field to change.

### Section 4 --- Tool registry

``` python
tools = {
    "get_current_time": get_current_time,
    "add_task": add_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "delete_task": delete_task,
    "get_task_summary": get_task_summary
}

allowed_tools = set(tools) | {"none"}
```

The registry maps the tool names returned by the model to real Python
functions.

This is important: the model can request only tools that the application
has registered and allowed.

### Section 5 --- Ollama connection

There are two functions for communicating with the model:

-   `ask_ai()` requests a JSON-formatted response for tool selection.
-   `ask_ai_text()` requests a normal text response for the final
    answer.

The distinction matters because a tool decision needs structured data,
while a conversational answer should be natural language.

### Section 6 --- Tool selection

`select_tool()` sends the model:

-   The tool definitions and their argument rules.
-   The previous conversation.
-   The results of tools already executed for the current request.
-   The current user request.

The model is instructed to return a JSON object containing:

``` json
{
  "tool": "add_task",
  "arguments": {
    "task": "Study Python",
    "priority": "High"
  },
  "reason": "The user requested a new task."
}
```

This is an example of the expected structure, not a guarantee that the
model will always return a perfect decision.

### Section 7 --- Tool execution

`execute_tool()` receives the selected tool name and arguments.

It checks that the tool exists, verifies that the arguments are a
dictionary, and then calls the registered Python function.

The `list_tasks` function accepts no arguments. The application
normalizes its arguments to an empty dictionary so that unsupported
filters generated by the model do not get passed to the function.

### Section 8 --- Final response

`generate_final_answer()` sends the user request, conversation history,
and actual tool results back to Qwen.

The model uses those results to produce a short conversational answer.

The final response prompt instructs the model not to invent task IDs or
claim an update unless an update tool appears in the execution history.
This is a prompt-level safeguard; it is not a complete guarantee against
model mistakes.

### Section 9 --- Main agent loop

`run_agent()` connects all the pieces.

It:

1.  Displays the terminal interface.
2.  Receives the user's request.
3.  Checks for exit commands.
4.  Creates a fresh scratchpad for the request.
5.  Asks Qwen to select a tool.
6.  Validates the decision.
7.  Prevents duplicate tool calls.
8.  Executes the tool.
9.  Repeats if another tool is needed, up to the iteration limit.
10. Generates the final response.
11. Updates conversation history.

The application entry point calls `run_agent()` when `main.py` is
executed directly.

------------------------------------------------------------------------

## 8. Important concepts

### What is an LLM?

A Large Language Model (LLM) is a model trained to understand and
generate language. In this project, Qwen interprets the user's request
and decides which tool should be used.

### What is a tool?

A tool is a Python function that gives the agent a specific capability.
For example, `add_task()` allows the agent to create a task.

### What is a tool registry?

A tool registry is a dictionary connecting tool names to Python
functions. It lets the application find and execute the function
selected by the model.

### What is conversation history?

Conversation history stores previous user and assistant messages in a
Python list. It helps the model understand follow-up requests during the
current application session.

Conversation history is stored in RAM and resets when the application
restarts.

### What is a scratchpad?

The scratchpad stores the results of tool executions for the current
request. It allows the model to inspect the output of one tool before
deciding what to do next.

The scratchpad is reset for each new user request.

### What is persistent memory?

In this project, `tasks.json` is the persistent task store. It saves
tasks between application runs.

It is different from conversation history: task data persists, but the
chat history does not.

### Is this a fully autonomous agent?

This is a beginner-friendly, tool-using AI agent with a controlled
execution loop. The model selects tools, Python executes them, and the
model can use their results to decide the next step.

It is not a long-running autonomous agent. It does not independently
plan days of work, monitor events in the background, or act without a
user request.

------------------------------------------------------------------------

## 9. Example interactions

### Add a task

**You:**

``` text
Add a task to finish my SQL practice with high priority.
```

The model should select `add_task` and provide the task description and
priority. Python creates the task, assigns an ID, saves it, and returns
the created task.

### List tasks

**You:**

``` text
Show me all my tasks.
```

The model selects `list_tasks`. Python returns the complete task list.

### Complete a task

**You:**

``` text
Mark task ID 2 as completed.
```

The model selects `update_task` with the task ID and
`status="Completed"`. Python checks the ID and updates the task.

### Multi-step request

**You:**

``` text
Find my highest-priority pending task and mark it completed.
```

The intended sequence is:

1.  Call `list_tasks`.
2.  Inspect the returned tasks.
3.  Identify a pending task with the highest priority.
4.  Call `update_task` with its ID and `status="Completed"`.
5.  Stop and report the result.

If multiple tasks have the same highest priority, the agent should ask
the user to choose rather than arbitrarily selecting one. A small local
model may not always follow this instruction reliably, so verify
important changes in the task data.

### Task summary

**You:**

``` text
Give me a summary of my tasks.
```

The model selects `get_task_summary`, and Python returns the total,
completed, pending, and high-priority pending counts.

------------------------------------------------------------------------

## 10. Error handling and safeguards

The application includes several basic safeguards.

  -----------------------------------------------------------------------
  Situation                           Expected behaviour
  ----------------------------------- -----------------------------------
  Task ID does not exist              Reject the update or deletion

  Invalid priority                    Reject the operation

  Invalid status                      Reject the operation

  Empty task description              Reject the operation

  Update contains no update fields    Reject the operation

  Task is already completed           Reject the repeated completion

  Unknown tool                        Reject the tool request

  Invalid tool arguments type         Reject the request

  Repeated identical tool call        Stop the execution loop

  Ollama request fails                Catch the request exception and
                                      display an error
  -----------------------------------------------------------------------

The Python functions are the authority for whether a task operation
succeeds. A model-generated statement is not proof that a change
occurred.

For important operations, inspect `tasks.json` or the returned Python
tool result to verify the change.

------------------------------------------------------------------------

## 11. Current limitations

This is a learning project, not a production-ready task management
application.

1.  **Local model limitations:** A 3B model may occasionally select an
    incorrect tool, produce unsupported arguments, or misunderstand a
    request.
2.  **Conversation history:** It exists only during the current session.
3.  **Task storage:** JSON is suitable for this small project, but it is
    not designed for concurrent users or large-scale data.
4.  **No authentication:** Anyone with access to the application and its
    files can use or change the task data.
5.  **No background execution:** The agent works only while the
    application is running and a user is interacting with it.
6.  **No web access:** It cannot search the internet or retrieve live
    external information.
7.  **No bulk task operations:** The current tools update or delete one
    task per call.
8.  **Limited orchestration:** The tool loop has a maximum of three
    iterations per request.

These limitations are intentional for the first agent. The goal is to
understand the fundamentals before introducing more complex frameworks
and infrastructure.

------------------------------------------------------------------------

## 12. Troubleshooting

### Ollama connection error

Check whether Ollama is running:

``` bash
ollama list
```

If needed, start the Ollama service:

``` bash
ollama serve
```

If the Ollama desktop application is already running, avoid starting a
second service instance.

### Model not found

Pull the model:

``` bash
ollama pull qwen2.5:3b
```

Confirm the model name in `main.py` matches the installed model.

### Requests module not found

Activate the virtual environment and install Requests:

``` bash
python -m pip install requests
```

### Tasks are not appearing after restart

Check that:

-   `tasks.json` exists.
-   You are running the application from the expected project directory.
-   The file contains valid JSON.
-   The application has permission to read and write the file.

### Agent selects an incorrect tool

Review the tool descriptions in `select_tool()` and the tool-selection
output printed in the terminal. Remember that prompt instructions guide
the model but do not guarantee correct decisions.

------------------------------------------------------------------------

## 13. Suggested testing checklist

Use these requests to test the main capabilities:

-   [ ] Ask for the current time.
-   [ ] Add a task with High priority.
-   [ ] Add a task without specifying priority.
-   [ ] List all tasks.
-   [ ] Update a task description.
-   [ ] Change a task's priority.
-   [ ] Mark a task as completed.
-   [ ] Reopen a completed task.
-   [ ] Delete one task.
-   [ ] Request a task summary.
-   [ ] Ask for a multi-step task operation.
-   [ ] Try an invalid task ID.
-   [ ] Try an invalid priority.
-   [ ] Try completing an already completed task.
-   [ ] Restart the application and confirm that tasks persist.

------------------------------------------------------------------------

## 14. What you learned by building Assistant AI

By completing this project, you have practised:

-   Connecting Python to a locally hosted LLM.
-   Sending prompts through an HTTP API.
-   Working with JSON responses.
-   Designing Python tools.
-   Building a tool registry.
-   Separating model decisions from Python execution.
-   Validating tool arguments.
-   Building a multi-step execution loop.
-   Maintaining conversation history.
-   Maintaining a per-request scratchpad.
-   Saving persistent data in JSON.
-   Handling common errors.

The most important architectural lesson is:

**The LLM decides what it wants to do. Python decides what it is allowed
to do and performs the actual operation.**

------------------------------------------------------------------------

## 15. Next step in the AI Agent learning journey

Assistant AI is Agent 01 in the `ai_agent_mastery` learning journey.

The next project is:

**Agent 02 --- Research Assistant**

The next stage will introduce an agent that can gather information, work
with external sources, and produce structured research results.

The goal is to build on the concepts learned here rather than hide them
behind a framework.

------------------------------------------------------------------------

## Project summary

  Item                    Details
  ----------------------- ------------------------
  Project name            `assistant_ai`
  Agent type              Daily Task Assistant
  Language                Python
  Model runtime           Ollama
  Model                   Qwen 2.5 3B
  Interface               Terminal
  Tools                   Six Python tools
  Persistent storage      `tasks.json`
  Conversation memory     In-memory Python list
  Tool execution memory   Per-request scratchpad
  Framework               No agent framework
  External API            Local Ollama API

**Build small. Understand deeply. Improve one agent at a time.**
