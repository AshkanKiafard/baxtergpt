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
        return "action_analyze_image"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("describe the image")
        # Add logic to generate a response to the user's question
        return []
    

class GetTime(Action):
    def name(self) -> Text:
        return "action_time"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("time")
        return []
    
class GetDate(Action):
    def name(self) -> Text:
        return "action_date"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("date")
        return []
    
class PlayGame(Action):
    def name(self) -> Text:
        return "action_game"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("start game")
        # Add logic to generate a response to the user's question
        return []
    
class GetChoice(Action):
    def name(self) -> Text:
        return "action_choice"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
          # Get slot values
        slot_value = tracker.get_slot("slot_name")  # Replace "slot_name" with the actual slot name
        
        # Get entity values
        entities = tracker.latest_message.get("entities", [])
        entity_value = None
        for entity in entities:
            if entity["entity"] == "entity_name":  # Replace "entity_name" with the actual entity name
                entity_value = entity["value"]
        
        
        
        dispatcher.utter_message("choice: " + slot_value + ", " + entity_value)
        # Add logic to generate a response to the user's question
        return []
    


class ActionHighFive(Action):
    def name(self) -> Text:
        return "action_high_five"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        dispatcher.utter_message("high_five")
        return []
    