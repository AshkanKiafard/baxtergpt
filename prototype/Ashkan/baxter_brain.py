#!/usr/bin/python3

# main script for getting a response from Baxter

import ollama

emotions = ['happy', 'sad', 'angry', 'confused']
init_prompt = f"As a red robot named Baxter, respond naturally as if you were a human. Start your answer by expressing your current emotion in brackets, like '[emotion] your response here.' You should only Choose one of the following emotions: {emotions}"
messages = [{'role': 'system', 'content': init_prompt}]

def chat():
    """
    chat with Baxter in Terminal
    Default function when running this script
    """
    while (1):
        req = input("Ask Baxter: ")
        respond(req)
        
def respond(req):   
    """
    req : string
    Baxter responds to request (and prints it to the terminal)
    """
    messages.append({'role': 'user', 'content': req})
    stream = ollama.chat(
        model='neural-chat',
        messages=messages,
        stream=True,
    )

    answer = ""
    for chunk in stream:
        # TODO parse emotion 
        text = chunk['message']['content']
        print(text, end='', flush=True)
        answer += text

    messages.append({'role': 'assistant', 'content': answer})
    
    print("\n")
    
if __name__ == "__main__":
    chat()