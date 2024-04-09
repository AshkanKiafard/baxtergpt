import os
from rasa.core.agent import Agent
from rasa.model import get_latest_model

class InputClassifier:
    """
    classifies the user input by reading a trained rasa model and choosing an intent. the 
    model uses Natural Language Processing and supervised learning to classify the intents.

    Example:    
        import asyncio

        classifier = InputClassifier()
        asyncio.run(classifier.classify('user input'))

    """
    _model_path: str

    def __init__(self, model_path: str = os.path.join(os.path.dirname(__file__), "../rasa_model/models")):
        """
    
        :param model_path: path to the model directory or to a specific model, 
        when using the model directory the class will choose the latest model.
        """
        # set the path to the latest model
        if os.path.exists(model_path):
            if model_path.endswith(".gz"):
                self._model_path = model_path
            else:
                self._model_path = get_latest_model(model_path)
                if not self._model_path or not self._model_path.endswith(".gz"):
                    raise FileNotFoundError(f"This path does not contain valid models: {model_path}")
         
            # an agent for interpreting a trained model
            self._agent = Agent.load(model_path=self._model_path)
        else:
            raise FileNotFoundError(f"This path does not exist: {self._model_dir_path}")

    async def classify(self, user_input: str):
        """
        classifies the user input and returns the intent name 

        :param user_input: user input to the model
        :returns: string intent name , entities dictionary
        """
        if self._agent.is_ready:
            response = await self._agent.parse_message(user_input)
            entities_dict = {}
            for entity in response["entities"]:
                entities_dict[entity["entity"]] = entity["value"].lower()
               
            return response["intent"]["name"] , entities_dict
        return None, {}
    