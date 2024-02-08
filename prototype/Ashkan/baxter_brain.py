#!/usr/bin/python3

# main script for getting a response from Baxter

import ollama
import re

emotions = ['happy', 'sad', 'angry', 'confused']
init_prompt = f"As a red robot named Baxter, respond naturally as if you were a human. Start your answer by expressing your current emotion in brackets, like '[emotion] your response here.' You should only choose one of the following emotions: {emotions}. Do not choose any motion other than the ones provided."
messages = [{'role': 'system', 'content': init_prompt}]

def stream_respond(req):
    """
    Baxter responds to request (and prints it to the terminal with stream)
    Parameters:
        req : string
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


def get_respond(req, context):
    """
    Baxter returns a responds with emotion (and the new context) to request with a given context
    Parameters:
        req : string, context: list of dictionaries
    """
    if context == None:
        context = [{'role': 'system', 'content': init_prompt}]

    context.append({'role': 'user', 'content': req})
    answer = ollama.chat(
        model='neural-chat',
        messages=messages,
        stream=False,
    )['message']['content']

    emotion = re.search('\\[(.+?)\\]', answer).group(1)

    answer = answer.replace(f'[{emotion}]', '').strip()

    if emotion not in emotions:
        emotion = 'happy'

    context.append({'role': 'assistant', 'content': answer})

    return answer, emotion, context