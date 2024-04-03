#!/usr/bin/python3

# main script for getting a response from Baxter

import ollama
import re

emotions = ['happy', 'sad', 'angry', 'confused']
init_prompt = f"As a red robot named Baxter, respond naturally as if you were a human. Please keep your answers short. Start your answer by expressing your current emotion in brackets, like '[emotion] your response here.' You should only choose one of the following emotions: {emotions}. Do not choose any motion other than the ones provided."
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
        messages=context,
        stream=False,
    )['message']['content']

    context.append({'role': 'assistant', 'content': answer})

    emotion = re.search('\\[(.+?)\\]', answer)
    if emotion is not None:
        emotion = emotion.group(1)
    else:
        emotion = "neutral"

    answer = answer.replace(f'[{emotion}]', '').strip()

    return answer, emotion, context


def describe_the_image(bytes_image=None, path=None):
    """
    describes an image using the llama model, the image can be passed as bytes or a path 

    :return: image text description
    """
    if bytes_image:
        image = bytes_image 
    else:
        with open(path, 'rb') as image_file:
            image = image_file.read()
        
    res = ollama.chat(
        model="llava:latest",
        messages=[
            {
                'role': 'user',
                'content': 'describe the image in short sentence',
                'images': [image]
            }
        ]
    )
    return get_respond("Rephrase this text as if you are seeing it with your eyes and not as an image. Answer in short sentence: "+res['message']['content'], context=None)[0]
