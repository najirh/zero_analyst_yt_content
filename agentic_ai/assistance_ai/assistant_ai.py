
import requests
import json
from datetime import datetime

MAX_ITERATIONS = 3
MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"


# ==========================================
# 1. TASK STORAGE
# ==========================================

def load_tasks():
    try:
        with open("tasks.json", "r") as file:
            content = file.read().strip()
            return json.loads(content) if content else []
    except FileNotFoundError:
        return []


def save_tasks():
    with open("tasks.json", "w") as file:
        json.dump(tasks, file, indent=4)


tasks = load_tasks()


# ==========================================
# 2. CUSTOM TOOLS
# ==========================================

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def add_task(task, priority="Medium"):
    if not task.strip():
        raise ValueError("Task description cannot be empty.")

    if priority not in ["High", "Medium", "Low"]:
        raise ValueError("Priority must be High, Medium, or Low.")

    new_id = max((t["id"] for t in tasks), default=0) + 1

    new_task = {
        "id": new_id,
        "task": task,
        "priority": priority,
        "status": "Pending"
    }

    tasks.append(new_task)
    save_tasks()
    return new_task


def list_tasks():
    return tasks


def update_task(task_id, task=None, priority=None, status=None):
    task_id = int(task_id)

    if task is not None and (
    not isinstance(task, str) or not task.strip()):
        raise ValueError("Task description must be a non-empty string.")

    for existing_task in tasks:
        if existing_task["id"] == task_id:

            if task is not None and not task.strip():
                raise ValueError("Task description cannot be empty.")

            if priority is not None and priority not in ["High", "Medium", "Low"]:
                raise ValueError("Invalid priority.")

            if status is not None and status not in ["Pending", "Completed"]:
                raise ValueError("Invalid status.")

            if status == "Completed" and existing_task["status"] == "Completed":
                raise ValueError("This task is already completed.")

            if task is not None:
                existing_task["task"] = task

            if priority is not None:
                existing_task["priority"] = priority

            if status is not None:
                existing_task["status"] = status

            save_tasks()
            return existing_task

    raise ValueError(f"Task with ID {task_id} not found.")


def delete_task(task_id):
    task_id = int(task_id)

    for existing_task in tasks:
        if existing_task["id"] == task_id:
            tasks.remove(existing_task)
            save_tasks()
            return existing_task

    raise ValueError(f"Task with ID {task_id} not found.")


def get_task_summary():
    return {
        "total": len(tasks),
        "completed": sum(t["status"] == "Completed" for t in tasks),
        "pending": sum(t["status"] == "Pending" for t in tasks),
        "high_priority_pending": sum(
            t["priority"] == "High" and t["status"] == "Pending"
            for t in tasks
        )
    }


# ==========================================
# 3. TOOL REGISTRY
# ==========================================

tools = {
    "get_current_time": get_current_time,
    "add_task": add_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "delete_task": delete_task,
    "get_task_summary": get_task_summary
}

allowed_tools = set(tools) | {"none"}


# ==========================================
# 4. OLLAMA CONNECTION
# ==========================================

def ask_ai(prompt, system_prompt):
    payload = {
        "model": MODEL,
        "system": system_prompt,
        "prompt": prompt,
        "format": "json",
        "stream": False
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()
    return json.loads(response.json()["response"])


def ask_ai_text(prompt, system_prompt):
    payload = {
        "model": MODEL,
        "system": system_prompt,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()["response"]


# ==========================================
# 5. TOOL SELECTION
# ==========================================

def select_tool(user_prompt, conversation_history, scratchpad):

    system_prompt = """
You are the decision-making engine of a Daily Task Assistant.

Your job is to select the correct Python tool for each user request.

AVAILABLE TOOLS:

1. get_current_time
   Arguments: {}

2. add_task
   Arguments: {"task": "string", "priority": "High/Medium/Low"}
   Default priority: Medium.

3. list_tasks
   Arguments: {}

   This tool accepts an EMPTY dictionary only.

   Valid call:
   {
       "tool": "list_tasks",
       "arguments": {}
   }

   Invalid calls:
   - {"priority": "High"}
   - {"status": "Pending"}
   - {"filters": {"priority": "High"}}
   - {"filters": {"status": "Pending"}}

   It always returns ALL tasks.
   You must inspect the returned task list yourself.
   Never pass filtering conditions to this tool.
   
   If list_tasks has already been executed and its result
    is available in the Agent Scratchpad, use that result.
    Do not call list_tasks again for the same request.

4. update_task
   Arguments: {
       "task_id": integer,
       "task": optional string,
       "priority": optional string,
       "status": optional string
   }

   Rules:
   - To complete a task, provide status="Completed".
   - To reopen a task, provide status="Pending".
   - To change priority, provide priority="High", "Medium", or "Low".
   - To rename a task, provide the new task description in "task".
   - Always provide at least one update field besides task_id.
   - Never call update_task with only task_id.

5. delete_task
   Arguments: {"task_id": integer}

6. get_task_summary
   Arguments: {}

7. none
   Arguments: {}
   Use when no further tool execution is required.

STRICT RULES:

1. Return only valid JSON.
2. Use only the exact tool names listed above.
3. Never invent tools, task IDs, or task information.
4. If a request requires identifying a task, call list_tasks first.
5. Read the actual list_tasks result from the Agent Scratchpad.
6. Use the correct task ID from the tool result.
7. For task completion, always include status="Completed".
8. For priority changes, always include the requested priority.
9. Never update or delete a task without its correct ID.
10. Never repeat a tool call when its result is already available.
11. Never claim an action succeeded before the tool executes.
12. Return none when the requested action is complete.
13. If multiple tasks match equally, ask the user to choose rather than guessing.

MULTI-STEP EXECUTION:

Example request:
"Find my highest-priority pending task and mark it completed."

Step 1: Call list_tasks.

Step 2: Inspect the actual tool result.
Select a Pending task with the highest priority:
High > Medium > Low.

Step 3: Call update_task with BOTH:
- The selected task_id
- status="Completed"

Example:
{
    "tool": "update_task",
    "arguments": {
        "task_id": 6,
        "status": "Completed"
    },
    "reason": "Completing the selected pending task."
}

After successful execution, return none.

OUTPUT FORMAT:

{
    "tool": "tool_name",
    "arguments": {},
    "reason": "brief explanation"
}

Return JSON only. No Markdown or additional text.
"""
    prompt = f"""
Previous conversation:
{json.dumps(conversation_history, indent=2)}

Previous tool executions:
{json.dumps(scratchpad, indent=2)}

Current user request:
{user_prompt}
"""

    return ask_ai(prompt, system_prompt)


# ==========================================
# 6. TOOL EXECUTION
# ==========================================

def execute_tool(tool_name, arguments):

    if tool_name == "none":
        return None

    if tool_name not in allowed_tools:
        raise ValueError(f"Unknown tool: {tool_name}")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    # list_tasks does not need any arguments.
    # Ignore filters invented by the LLM.
    if tool_name == "list_tasks":
        arguments = {}

    return tools[tool_name](**arguments)


# ==========================================
# 7. FINAL RESPONSE
# ==========================================

def generate_final_answer(user_prompt, history, scratchpad):

    system_prompt = """
You are a Daily Task Assistant.

Rules:
1. Use only the actual tool execution results.
2. Never claim a task was updated unless update_task
   appears in the execution history.
3. If no update_task was executed, clearly say
   that no task was updated.
4. Never invent task IDs or results.
5. Keep responses short and clear.
"""

    prompt = f"""
Previous conversation:
{json.dumps(history, indent=2)}

Current user request:
{user_prompt}

Tool execution results:
{json.dumps(scratchpad, indent=2)}
"""

    return ask_ai_text(prompt, system_prompt)


# ==========================================
# 8. MAIN AGENT
# ==========================================


def run_agent():

    print("\n===== DAILY TASK ASSISTANT =====")
    print("Type 'exit' to stop.")

    conversation_history = []

    while True:

        user_prompt = input("\nYou: ").strip()

        # Exit application
        if user_prompt.lower() in ["exit", "quit", "stop"]:
            print("\nAI: Goodbye! Have a productive day.")
            break

        if not user_prompt:
            continue

        # Working memory for the current request
        scratchpad = []
        executed_calls = set()

        try:

            # Multi-step tool execution loop
            for iteration in range(MAX_ITERATIONS):

                decision = select_tool(
                    user_prompt,
                    conversation_history,
                    scratchpad
                )

                # Validate LLM response
                if not isinstance(decision, dict):
                    raise ValueError("Invalid response from AI.")

                tool_name = decision.get("tool")
                arguments = decision.get("arguments", {})

                # Validate tool name
                if tool_name not in allowed_tools:
                    raise ValueError(f"Invalid tool: {tool_name}")

                # Validate arguments
                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Tool arguments must be a dictionary."
                    )

                # Normalize list_tasks arguments
                if tool_name == "list_tasks":
                    arguments = {}

                print("Selected Tool:", tool_name)
                print("Arguments:", arguments)

                # Stop when LLM decides no more tools are needed
                if tool_name == "none":
                    break

                # Prevent duplicate tool execution
                call_key = (
                    tool_name,
                    json.dumps(arguments, sort_keys=True)
                )

                if call_key in executed_calls:
                    print("Duplicate tool call detected. Stopping execution.")
                    break

                executed_calls.add(call_key)

                # Execute selected Python tool
                result = execute_tool(tool_name, arguments)

                # Store actual execution result
                scratchpad.append({
                    "tool": tool_name,
                    "result": result
                })

                # Stop after successful task modification
                if tool_name in [
                    "add_task",
                    "update_task",
                    "delete_task"
                ]:
                    break

            # Generate final conversational response
            final_answer = generate_final_answer(
                user_prompt,
                conversation_history,
                scratchpad
            )

            # Update conversation history
            conversation_history.extend([
                {
                    "role": "user",
                    "content": user_prompt
                },
                {
                    "role": "assistant",
                    "content": final_answer
                }
            ])

            print("\nAI:", final_answer)

        except (
            ValueError,
            TypeError,
            KeyError,
            requests.exceptions.RequestException
        ) as error:

            print("\nError:", error)


# Application entry point
if __name__ == "__main__":
    run_agent()



# ==========================================
# 9. APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run_agent()
