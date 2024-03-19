# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions


from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

class ActionRequest(Action):
    def name(self) -> Text:
        return "action_out_of_scope"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("out_of_scope")
        # Add logic to generate a response to the user's question
        return []

class ActionRepeatMessage(Action):
    def name(self) -> Text:
        return "action_repeat_message"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # latest_message = tracker.latest_message.get('text', None)
       
        dispatcher.utter_message("repeat")
        
        return []

class ActionStopConversation(Action):
    def name(self) -> Text:
        return "action_stop_conversation"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        dispatcher.utter_message("stop")
        return []


class ImageDescriptorRequest(Action):
    def name(self) -> Text:
        return "action_describe_image"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("describe the image")
        # Add logic to generate a response to the user's question
        return []