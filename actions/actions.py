# This files contains your custom actions which can be used to run
# custom Python code.

from transformers import pipeline
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


class ActionCheckSymptoms(Action):
    def name(self) -> Text:
        return "action_check_symptoms"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        symptoms_uri = ["back", "belly","burning sensation","urinate","lower abdomen"]
        symptoms_resp = ["coughing", "nasal congestion","high fever","difficulty breathing","trouble breathing","can't breathe"]
        symptoms_skin = ["athlete's foot", "swelling","candidiasis","red skin","infected","pus"]  
        user_message = tracker.latest_message.get("text", "").lower()

        matched_symptoms_uri = [symptom for symptom in symptoms_uri if symptom in user_message]
        matched_symptoms_resp = [symptom for symptom in symptoms_resp if symptom in user_message]
        matched_symptoms_skin = [symptom for symptom in symptoms_skin if symptom in user_message]
        
        if len(matched_symptoms_uri) >= 2:
            return [dispatcher.utter_message(template="utter_advise_uri_infec")]
        elif len(matched_symptoms_resp) >= 2:
            return [dispatcher.utter_message(template="utter_advise_resp_infec")]
        elif len(matched_symptoms_skin) >= 2:
            return [dispatcher.utter_message(template="utter_advise_skin_infec")]
        else:
            return [
                dispatcher.utter_message(template="utter_not_known_sympt"),
                dispatcher.utter_message(template="utter_hospital")
            ]

text_generator = pipeline("text-generation", model="gpt2")
  
class ActionCheckBite(Action):
    def name(self) -> Text:
        return "action_check_bite"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        mosquito_bite = ["swelling", "red","itching"]
        wasp_sting = ["hurts", "swelling","red"]
        wasp_important = ["difficulty breathing", "swollen","nauseous"]
        
        # Obter a última mensagem do utilizador
        user_message = tracker.latest_message.get("text", "").lower()

        # Detetar sintomas com base na mensagem do utilizador
        matched_mosquito_bite = [symptom for symptom in mosquito_bite if symptom in user_message]
        matched_wasp_sting = [symptom for symptom in wasp_sting if symptom in user_message]
        matched_wasp_important = [symptom for symptom in wasp_important if symptom in user_message]
        
        if len(matched_mosquito_bite) >= 2:
            response = "It appears you have symptoms of a mosquito bite. To treat them, you should apply cold compresses, avoid scratching the area of the bite and, if necessary, take antihistamines."
        elif len(matched_wasp_important) >= 1:
            response = "You have severe symptoms of a bee or wasp sting. You should go to hospital immediately if you have company or call 112."
        elif len(matched_wasp_sting) >= 2:
            response = "Its symptoms are those of a bee or a wasp sting. You should remove the stinger as soon as possible and wash the stung area and apply ice. You should also apply ointments or creams containing hydrocortisone, calamine or baking soda to relieve itching and irritation. "
        else:
            return [
                dispatcher.utter_message(template="utter_not_known_bite"),
                dispatcher.utter_message(template="utter_hospital")
            ]        
        # Gerar uma resposta mais fluída e natural usando o modelo de geração de texto da Hugging Face
        generated_response = text_generator(response, max_length=50, num_return_sequences=1, temperature=0.7)[0]['generated_text']
        
        dispatcher.utter_message(text=generated_response)
        
        return []
