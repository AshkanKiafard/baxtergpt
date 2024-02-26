

# Training the model

1. open a terminal
2. activate the environment where rasa is installed.
3. navigate to the ``baxtergbt/rasa/`` folder and run the following command:

> rasa train

the trained model can be found in ``baxtergbt/rasa/models``.

# Testing the model

to run the predefined tests enter the following command:
> rasa test

to start an interactive mode with a chatbot do the following:
1. open a terminal and run the following command to start the costum actions server:
> rasa run actions

2. open another terminal and run:
> rasa shell
