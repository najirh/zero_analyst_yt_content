
# print("Hello, World!")

# import dependencies
import requests


def ask_ai(prompt):
    # send prompt as payload to our ollama model and capture the response
    
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model" : "qwen2.5:3b",
        "prompt": prompt,
        "stream": False
    }
    
    response = requests.post(url, json=payload)
    response.raise_for_status()  # Raise an exception for HTTP errors
    
    result = response.json()
    
    return result["response"]  # Return the AI response from the JSON result


#  main application
print("=======================")
print("     MY FIRST AI ASISTANT")
print("=========================")
print('type "exit" or "quit" to end the session.')


while True:
    user_prompt = input("\n What would you like to ask? ")
    
    if user_prompt.lower() in ["exit", "quit"]:
        print("Exiting the AI assistant. Goodbye!")
        break
    
    answer = ask_ai(user_prompt)
    
    print("\n AI RESPONSE:")
    print(answer)
    print('type "exit" or "quit" to end the session.')
