

# Training the model

1. open a terminal
2. activate the environment where rasa is installed.
3. navigate to the ``baxtergbt/rasa/`` folder and run the following command:

> rasa train nlu

the trained model can be found in ``baxtergbt/rasa/models``.

# Testing the model

to start an interactive mode with a chatbot, navigate to `src/rasa_model` and run the following command in the termainal:

> rasa shell