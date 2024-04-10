# This files contains custom actions which are used only for testing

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
        return []

class ActionRepeatMessage(Action):
    def name(self) -> Text:
        return "action_repeat_message"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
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
        
        dispatcher.utter_message("image analyzer")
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
        slot_value = tracker.get_slot("slot_name") 
        
        # Get entity values
        entities = tracker.latest_message.get("entities", [])
        entity_value = None
        for entity in entities:
            if entity["entity"] == "entity_name":  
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
    