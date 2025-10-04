from botbuilder.ai.luis import LuisApplication, LuisPredictionOptions, LuisRecognizer

luis_app = LuisApplication(
    "LUIS_APP_ID",
    "LUIS_API_KEY",
    "https://<region>.api.cognitive.microsoft.com/"
)
luis_recognizer = LuisRecognizer(luis_app)

# Inside analyze_symptom_step
luis_result = await luis_recognizer.recognize(step_context.context)
intent = LuisRecognizer.top_intent(luis_result)

if intent == "Headache":
    suggestion = "You may need to consult a Neurologist."
elif intent == "ChestPain":
    suggestion = "You may need to consult a Cardiologist."
...
