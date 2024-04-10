# main script for getting a response from Baxter

import ollama, re, json

emotions: list
init_prompt: str
image_prompt: str

with open("../resources/data/settings.json") as file:
    data = json.load(file)["model"]
    emotions = data["emotions"]
    init_prompt = data["chat_prompt"]
    image_prompt = data["image_prompt"]


messages = [{'role': 'system', 'content': init_prompt}]

def stream_respond(req):
    """
    Baxter responds to request (and prints it to the terminal with stream).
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
    Baxter returns a response with emotion (and the new context) to request with a given context.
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

    # find the emotion in text using regex
    emotion = re.search('\\[(.+?)\\]', answer)
    if emotion is not None:
        emotion = emotion.group(1).lower().strip()
        orig_emotion = emotion
        # replace emotion if it's not a predefined emotion
        if emotion not in emotions:
            emotion = "neutral"
    else:
        emotion = "neutral"
        orig_emotion = emotion

    answer = answer.replace(f'[{orig_emotion}]', '').strip()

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
    return get_respond(image_prompt + res['message']['content'], context=None)[0]
