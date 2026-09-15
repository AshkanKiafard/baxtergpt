# ![](resources/img/logo.png) BaxterGPT 

https://github.com/user-attachments/assets/cbed0321-c155-46fa-8500-bbe40ec848b4

BaxterGPT is a project that aims to establish a simple way for an interaction
between humans and an industrial robot called Baxter. <p>
BaxterGPT uses the lightweight `neural-chat` speech recognition model to generate
simple answers and an image recognition model `llava` (both made by ollama team).
Baxter operates on a wide range of emotions, combined with body gestures and
facial expressions to simulate a human-like behaviour during the conversation.

## Overview
<p>
The following image shows an overview of the project components and their interaction. The client is used for controlling the chat flow and generating responses. It uses the following 3rd party services:

1. Ollama models such as `neural-chat` for generating context-based conversational responses and `llava` model for analysing an image and describing its content.
2. Google Text-To-Speech API to convert text to voice.
3. Whisper Speech-To-Text API from openai to convert audio files to text.
4. Rasa is used for building conversational AI and chatbots. It provides tools for natural language understanding (NLU) and dialogue management.

The dialog logic (services/main_chat_service.py) contains the implementation of the chat logic and uses audio_service that provides functions for recording and playing audio files. The GUI is used for configuring connections to the server and displaying the chat.

The client communicate with the server via sockets and can send and receive data such as emotions, facial expressions and audio duration. It receives also data from the server such as image data for the image analyzer.

<p>

[![Component Diagram](resources/img/component_diagram.png)](#)

<p>
The server is used for the communication with the client and to controll Baxter's movements and expressions. The server node receives data from the client as mentioned previously and publishes them to all other nodes that makes use of them. 

The gesture node subscribes to the emotion data and reads prerecorded gesture csv files and run them based on the required emotion. It uses also the audio duration data to make Baxter's movement synchronized with the speech.

The screen node subscribes to face expression data and displays predefined animations based on that.

The image sender node is used to make an image from Baxter's head camera and send it back to the server node which forwards it to the client.
 
The head node implements a feature for detecting nearby faces and to track them using the head camera.


</p>

## Installation
### Server-side
The server packages are located in the 

1. Clone a copy of this project.
2. Checkout to the branch ros_branch:

> git checkout ros_branch

3. Make all files in src/ executable:

> chmod +x file.py

### Client-side

1. Install Ollama from [ollama](https://ollama.com/)
2. After installation open a command line and run the following to install required models:
> ollama run neural-chat

> ollama run llava

3. Install the requirements:
> pip install -r requirements.txt

4. Run this in the terminal:

> python -m spacy download en_core_web_sm

## Usage
After the installation process is finished, follow this steps to start your
first conversation.

### Server-side
Check the launch file and change the IP adresse of the server to your PC's IP address.

Run the following command to start the server:

>  roslaunch baxtergpt setup.launch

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

## Rasa
### Overview
Rasa is used for building conversational AI. It provides tools for natural language understanding (NLU) and dialogue management.

Training a model to classify user input and control the chat flow. It involves identifing the intention or the purpose behind the user input (see image below).

![Rasa nlu](resources/img/rasa_nlu.png) 


### Training the model

1. open a terminal
2. activate the environment where rasa is installed.
3. navigate to the ``baxtergbt/rasa/`` folder and run the following command:

> rasa train nlu

the trained model can be found in ``baxtergbt/rasa/models``.

### Testing the model

to start an interactive mode with a chatbot, navigate to `src/rasa_model` and run the following command in the termainal:

> rasa shell


### Commands and requests
BaxterGPT recognized certain commands in users input with the help of Rasa model, such as:
- `repeat`: Simply repeats the last sentence (Say "Can you repeat?", "What did you say?", etc.)
- `analyze image`: Describes the surrounding area (Say "What are you seeing?", "Describe what you see", etc.)
- `high_five`: Baxter high fives you! (Say "High five!", "Give me five!", etc.)
- `start game`: Starts a simple rock paper scissors game (Say "Let's play rock paper scissors", etc.)
- `choose_option`: Choose what you want to pick in RPS after starting the game (Say "I choose rock",  "I'll go with paper", etc.)
- `date`: Baxter tells you the date (Say "Which date do we have?", etc.)
- `time`: Baxter tells you the time (Say "What time it is?", etc.)
- `stop`: Baxter stops answering and tucks itself (Say "Goodbye", "Bye!", "End the conversation", etc.)
- `out of scope`: No command detected in user input (Say "Tell me story", etc.)

**To see a list of examples for each command, read rasa_model/data/nlu.yml**
