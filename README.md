# ![](resources/img/logo.png) BaxterGPT 
BaxterGPT is a project that aims to establish a simple way for an interaction
between humans and an industrial robot called Baxter. <p>
BaxterGPT uses the lightweight `neural-chat` speech recognition model to generate
simple answers and an image recognition model `llava` (both made by ollama team).
Baxter operates on a wide range of emotions, combined with body gestures and
facial expressions to simulate a human-like behaviour during the conversation.

## Overview

![Component Diagram](resources\img\component_diagram.png) <p>
This image shows an overview of the project components. <p>

<img src="resources\img\component_diagram.png" alt="Component Diagram" width="90%">

## Setup
### Server-side
for more details checkout to the branch `ros_branch`:
> git checkout ros_branch

### Client-side

## Usage
After the installation process is finished, follow this steps to start your
first conversation.
### Server-side

### Client-side
To begin a conversation, simply run the `src\init_client.py` script. <p>

```python src\init_client.py```

![Setup Window](resources/img/setup_window.png) <p>
A setup window will show up. Insert your IP, the destination IP of the
server-side computer and the connection port into the specified fields.
Choose the correct recording device from the list. For testing purposes,
you can also specify whether you want to have an online or an offline 
conversation. Mark the `Offline Mode` checkbox to init the dialogue without
connecting to the server. Don't forget to test your recording device 
before connecting! <p>

Unmark the `Offline Mode` checkbox and press the `Connect` button to proceed. 
A new window should pop up. <p>
![Setup Window](resources/img/chat_window.png) <p>
This is the chat window. Here you can read the whole conversation. The
current state of the dialogue is shown in the bottom part. If offline mode is
set, the conversation will begin shortly after. In the online mode, a 
connection between the client and the server must be initialized first. <p>
To answer, simply talk into a microphone when the message `Recording your message`
appears on the screen. To stop the dialogue, answer with something like
`Goodbye, Baxter!` and wait for the response, or simply close the chat window. <p>

New chat can be started at any time by clicking the `Connect` button again.

### Commands
BaxterGPT recognized certain commands, such as:
- `Repeat`: Simply repeats the last sentence;
- `What do you see`: 