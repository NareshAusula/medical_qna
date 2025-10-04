# # import os, json
# # import google.generativeai as genai
# # from aiohttp import web
# # from botbuilder.core import (
# #     BotFrameworkAdapterSettings,
# #     ConversationState,
# #     MemoryStorage,
# #     BotFrameworkAdapter,
# #     ActivityHandler,
# #     TurnContext
# # )

# # genai.configure(api_key="AIzaSyAkvEzBriFonJMsKQVcDA5SdlnM8std5t0")

             
# # # --- Binary Classifier: Emergency Detection ---
# # def binary_emergency_check(user_input: str) -> bool:
# #     model = genai.GenerativeModel("gemini-2.0-flash")
# #     prompt = f"""    Does this message describe a medical emergency (severe chest pain, difficulty breathing, unconscious, bleeding, stroke, etc.)?

# #     Input: "{user_input}"

# #     Respond ONLY with:
# #     1 → Emergency
# #     0 → Not Emergency
# #     """
# #     response = model.generate_content(prompt)
# #     return response.text.strip() == "1"

# # # --- Multi-class Classifier ---
# # def classify_intent(user_input: str) -> dict:
# #     model = genai.GenerativeModel("gemini-2.0-flash")
# #     prompt = f"""
# #     Classify into one intent and extract entities.

# #     INTENTS: Greeting, CheckSymptoms, BookAppointment, CancelAppointment, Goodbye, OutOfScope
# #     ENTITIES: symptom, duration, severity, date, time, doctor

# #     Respond only in JSON.

# #     User said: "{user_input}"
# #     """
# #     response = model.generate_content(prompt)
# #     try:
# #         return json.loads(response.text.strip())
# #     except:
# #         return {"intent": "OutOfScope", "entities": {}}
      
# # # --- Main Handler Function ---
# # def handle_user_request(user_text: str):
# #     """
# #     Orchestrates the classification process.
# #     1. Checks for an emergency.
# #     2. If not an emergency, classifies the general intent.
# #     """
# #     print(f"Processing input: '{user_text}'")
    
# #     # **Step 1: Prioritize the emergency check**
# #     if binary_emergency_check(user_text):
# #         print("\n--- RESULT ---")
# #         print("Intent: **Emergency**")
# #         print("ACTION: Escalate to a human operator or advise calling emergency services immediately.")
# #     else:
# #         # **Step 2: If it's not an emergency, proceed with normal classification**
# #         print("\nNot an emergency. Checking for other intents...")
# #         intent_data = classify_intent(user_text)
        
# #         print("\n--- RESULT ---")
# #         print(f"Intent: **{intent_data.get('intent')}**")
# #         print(f"Entities: {intent_data.get('entities', {})}")
# #         # Here you would add logic to handle different intents
# #         # e.g., if intent_data.get('intent') == 'CheckSymptoms': ...


# # # --- Example Usage ---
# # print("--- Example 1: Non-Emergency ---")
# # handle_user_request("I have a symptoms of headache")

# # print("\n" + "="*40 + "\n")

# # print("--- Example 2: Emergency ---")
# # handle_user_request("I have severe chest pain and I can't breathe")


# # # --- LLM Medical Summary ---
# # def medical_summary(data: dict) -> str:
# #     model = genai.GenerativeModel("gemini-2.0-flash")
# #     prompt = f"""
# #     Patient info: {json.dumps(data, indent=2)}

# #     Provide:
# #     - Possible medical condition (short, in medical terms)
# #     - Which specialist doctor to consult
# #     - Next-step guidance
# #     - Always end with: "⚠️ This is not a medical diagnosis. Please consult a doctor."
# #     """
# #     response = model.generate_content(prompt)
# #     return response.text.strip()

# # # --- Questionnaire (example 5 Qs, can be 30+) ---
# # QUESTIONS = [
# #     "Open a tight or new jar",
# #     "Write",
# #     "Turn a key",
# #     "Prepare a meal",
# #     "Carry a shopping bag"
# # ]

# # OPTIONS = [
# #     "1. No Difficulty",
# #     "2. Mild Difficulty",
# #     "3. Moderate Difficulty",
# #     "4. Severe Difficulty",
# #     "5. Unable To Do"
# # ]

# # # --- Bot Logic ---
# # # --- Bot Logic with Onboarding ---
# # class MedicalBot(ActivityHandler):
# #     def __init__(self, conversation_state: ConversationState):
# #         self.conversation_state = conversation_state
# #         self.state = {
# #             "intent": None,
# #             "entities": {},
# #             "q_index": 0,
# #             "answers": {},
# #             "user_info": {"name": None, "age": None}
# #         }
# #         self.greeted = False

# #     async def on_message_activity(self, turn_context: TurnContext):
# #         user_msg = turn_context.activity.text.strip()

# #         # --- Step 1: Emergency check first ---
# #         if binary_emergency_check(user_msg):
# #             await turn_context.send_activity("🚨 This looks like an emergency. Please call your local emergency number immediately!")
# #             self.reset_state()
# #             return

# #         # --- Step 2: Onboarding Flow (Name + Age) ---
# #         if not self.greeted:
# #             await turn_context.send_activity(
# #                 "👋 Hi, I am NLP for a Medical Clinic to check your health symptoms and suggest a consultant. What is your name?"
# #             )
# #             self.greeted = True
# #             return

# #         if self.state["user_info"]["name"] is None:
# #             # Save name (strip common phrases like "my name is")
# #             name = user_msg.replace("my name is", "").replace("I'm", "").replace("I am", "").strip()
# #             self.state["user_info"]["name"] = name
# #             await turn_context.send_activity(f"😊 Nice to meet you, {name}!\nNow, could you please tell me your age?")
# #             return

# #         if self.state["user_info"]["age"] is None:
# #             # Save age (basic numeric check)
# #             self.state["user_info"]["age"] = user_msg
# #             await turn_context.send_activity(
# #                 f"✅ Thanks {self.state['user_info']['name']}. I have noted your age as {user_msg}.\n"
# #                 "Now, please describe your symptoms or what you’d like help with."
# #             )
# #             return

# #         # --- Step 3: Normal flow (Intent Classification + Questionnaire) ---
# #         if not self.state["intent"]:
# #             result = classify_intent(user_msg)
# #             self.state["intent"] = result["intent"]
# #             self.state["entities"] = result.get("entities", {})

# #             if self.state["intent"] == "Greeting":
# #                 await turn_context.send_activity(f"👋 Hello {self.state['user_info']['name']}! Please describe your symptoms.")
# #             elif self.state["intent"] == "CheckSymptoms":
# #                 await turn_context.send_activity("🩺 Let's do a short assessment about your daily activities.")
# #                 await self.ask_next_question(turn_context)
# #             elif self.state["intent"] == "BookAppointment":
# #                 await turn_context.send_activity("📅 Sure! When would you like to book the appointment?")
# #             elif self.state["intent"] == "CancelAppointment":
# #                 await turn_context.send_activity("❌ Okay, which appointment would you like to cancel?")
# #             elif self.state["intent"] == "Goodbye":
# #                 await turn_context.send_activity("👋 Take care and stay healthy!")
# #                 self.reset_state()
# #             else:
# #                 await turn_context.send_activity("❓ Sorry, I didn’t understand. Can you rephrase?")

# #         elif self.state["intent"] == "CheckSymptoms":
# #             q_index = self.state["q_index"]
# #             self.state["answers"][QUESTIONS[q_index]] = user_msg
# #             self.state["q_index"] += 1

# #             if self.state["q_index"] < len(QUESTIONS):
# #                 await self.ask_next_question(turn_context)
# #             else:
# #                 # After last question → summary from LLM
# #                 summary = medical_summary({
# #                     "user": self.state["user_info"],
# #                     "entities": self.state["entities"],
# #                     "answers": self.state["answers"]
# #                 })
# #                 await turn_context.send_activity(summary)
# #                 self.reset_state()

# #     async def ask_next_question(self, turn_context: TurnContext):
# #         q_index = self.state["q_index"]
# #         question = f"**Question {q_index+1} of {len(QUESTIONS)}:** {QUESTIONS[q_index]}"
# #         options_text = "\n".join(OPTIONS)
# #         await turn_context.send_activity(f"{question}\n\n{options_text}")

# #     def reset_state(self):
# #         self.state = {
# #             "intent": None,
# #             "entities": {},
# #             "q_index": 0,
# #             "answers": {},
# #             "user_info": {"name": None, "age": None}
# #         }
# #         self.greeted = False

# # # --- Web Server Setup ---
# # APP_ID = os.environ.get("MicrosoftAppId", "")        # Leave blank for local dev
# # APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")

# # adapter_settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
# # adapter = BotFrameworkAdapter(adapter_settings)``

# # memory = MemoryStorage()
# # conversation_state = ConversationState(memory)
# # bot = MedicalBot(conversation_state)

# # async def messages(req: web.Request) -> web.Response:
# #     try:
# #         body = await req.json()
# #         auth_header = req.headers.get("Authorization", "")
# #         response = await adapter.process_activity(body, auth_header, bot.on_turn)

# #         if response:
# #             return web.json_response(data=response.body, status=response.status)
# #         return web.Response(status=201)

# #     except Exception as e:
# #         return web.Response(text=f"Error: {str(e)}", status=500)

# # app = web.Application()
# # app.router.add_post("/api/messages", messages)

# # if __name__ == "__main__":
# #     web.run_app(app, host="localhost", port=3978)

# import os, json, traceback
# import google.generativeai as genai
# from aiohttp import web
# from botbuilder.core import (
#     BotFrameworkAdapterSettings,
#     ConversationState,
#     MemoryStorage,
#     BotFrameworkAdapter,
#     ActivityHandler,
#     TurnContext
# )

# # --- Configure Gemini ---
# genai.configure(api_key="YOUR_API_KEY_HERE")  # replace with your Gemini key


# # --- Emergency Check ---
# def binary_emergency_check(user_input: str) -> bool:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""Does this message describe a medical emergency 
#     (severe chest pain, difficulty breathing, unconscious, bleeding, stroke, etc.)?

#     Input: "{user_input}"

#     Respond ONLY with:
#     1 → Emergency
#     0 → Not Emergency
#     """
#     response = model.generate_content(prompt)
#     return response.text.strip() == "1"


# # --- Multi-class Classifier ---
# def classify_intent(user_input: str) -> dict:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""
#     Classify into one intent and extract entities.

#     INTENTS: Greeting, CheckSymptoms, BookAppointment, CancelAppointment, Goodbye, OutOfScope
#     ENTITIES: symptom, duration, severity, date, time, doctor

#     Respond only in JSON.

#     User said: "{user_input}"
#     """
#     response = model.generate_content(prompt)
#     try:
#         return json.loads(response.text.strip())
#     except:
#         return {"intent": "OutOfScope", "entities": {}}


# # --- Medical Summary ---
# def medical_summary(data: dict) -> str:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""
#     Patient info: {json.dumps(data, indent=2)}

#     Provide:
#     - Possible medical condition (short, in medical terms)
#     - Which specialist doctor to consult
#     - Next-step guidance
#     - Always end with: "⚠️ This is not a medical diagnosis. Please consult a doctor."
#     """
#     response = model.generate_content(prompt)
#     return response.text.strip()


# # --- Questionnaire ---
# QUESTIONS = [
#     "Open a tight or new jar",
#     "Write",
#     "Turn a key",
#     "Prepare a meal",
#     "Carry a shopping bag"
# ]

# OPTIONS = [
#     "1. No Difficulty",
#     "2. Mild Difficulty",
#     "3. Moderate Difficulty",
#     "4. Severe Difficulty",
#     "5. Unable To Do"
# ]


# # --- Bot Logic ---
# class MedicalBot(ActivityHandler):
#     def __init__(self, conversation_state: ConversationState):
#         self.conversation_state = conversation_state
#         self.state = {
#             "intent": None,
#             "entities": {},
#             "q_index": 0,
#             "answers": {},
#             "user_info": {"name": None, "age": None}
#         }
#         self.greeted = False

#     async def on_message_activity(self, turn_context: TurnContext):
#         user_msg = turn_context.activity.text.strip()

#         # --- Emergency check first ---
#         if binary_emergency_check(user_msg):
#             await turn_context.send_activity("🚨 This looks like an emergency. Please call your local emergency number immediately!")
#             self.reset_state()
#             return

#         # --- Onboarding flow ---
#         if not self.greeted:
#             await turn_context.send_activity(
#                 "👋 Hi, I am NLP for a Medical Clinic to check your health symptoms and suggest a consultant. What is your name?"
#             )
#             self.greeted = True
#             return

#         if self.state["user_info"]["name"] is None:
#             name = user_msg.replace("my name is", "").replace("I'm", "").replace("I am", "").strip()
#             self.state["user_info"]["name"] = name
#             await turn_context.send_activity(f"😊 Nice to meet you, {name}!\nNow, could you please tell me your age?")
#             return

#         if self.state["user_info"]["age"] is None:
#             self.state["user_info"]["age"] = user_msg
#             await turn_context.send_activity(
#                 f"✅ Thanks {self.state['user_info']['name']}. I have noted your age as {user_msg}.\n"
#                 "Now, please describe your symptoms or what you’d like help with."
#             )
#             return

#         # --- Intent classification & normal flow ---
#         if not self.state["intent"]:
#             result = classify_intent(user_msg)
#             self.state["intent"] = result["intent"]
#             self.state["entities"] = result.get("entities", {})

#             if self.state["intent"] == "Greeting":
#                 await turn_context.send_activity(f"👋 Hello {self.state['user_info']['name']}! Please describe your symptoms.")
#             elif self.state["intent"] == "CheckSymptoms":
#                 await turn_context.send_activity("🩺 Let's do a short assessment about your daily activities.")
#                 await self.ask_next_question(turn_context)
#             elif self.state["intent"] == "BookAppointment":
#                 await turn_context.send_activity("📅 Sure! When would you like to book the appointment?")
#             elif self.state["intent"] == "CancelAppointment":
#                 await turn_context.send_activity("❌ Okay, which appointment would you like to cancel?")
#             elif self.state["intent"] == "Goodbye":
#                 await turn_context.send_activity("👋 Take care and stay healthy!")
#                 self.reset_state()
#             else:
#                 await turn_context.send_activity("❓ Sorry, I didn’t understand. Can you rephrase?")

#         elif self.state["intent"] == "CheckSymptoms":
#             q_index = self.state["q_index"]
#             self.state["answers"][QUESTIONS[q_index]] = user_msg
#             self.state["q_index"] += 1

#             if self.state["q_index"] < len(QUESTIONS):
#                 await self.ask_next_question(turn_context)
#             else:
#                 summary = medical_summary({
#                     "user": self.state["user_info"],
#                     "entities": self.state["entities"],
#                     "answers": self.state["answers"]
#                 })
#                 await turn_context.send_activity(summary)
#                 self.reset_state()

#     async def ask_next_question(self, turn_context: TurnContext):
#         q_index = self.state["q_index"]
#         question = f"**Question {q_index+1} of {len(QUESTIONS)}:** {QUESTIONS[q_index]}"
#         options_text = "\n".join(OPTIONS)
#         await turn_context.send_activity(f"{question}\n\n{options_text}")

#     def reset_state(self):
#         self.state = {
#             "intent": None,
#             "entities": {},
#             "q_index": 0,
#             "answers": {},
#             "user_info": {"name": None, "age": None}
#         }
#         self.greeted = False


# # --- Web Server Setup ---
# APP_ID = os.environ.get("MicrosoftAppId", "")        # blank for local dev
# APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")

# adapter_settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
# adapter = BotFrameworkAdapter(adapter_settings)

# memory = MemoryStorage()
# conversation_state = ConversationState(memory)
# bot = MedicalBot(conversation_state)

# class EchoBot(ActivityHandler):
#     async def on_message_activity(self, turn_context: TurnContext):
#         await turn_context.send_activity(f"You said: {turn_context.activity.text}")


# async def messages(req: web.Request) -> web.Response:
#     try:
#         body = await req.json()
#         print("📩 Incoming body:", body)

#         auth_header = req.headers.get("Authorization", "")
#         print("🔑 Auth header:", auth_header)

#         response = await adapter.process_activity(
#             body, auth_header, bot.on_turn
#         )

#         if response:
#             print("✅ Adapter response:", response.body)
#             return web.json_response(data=response.body, status=response.status)

#         print("✅ Adapter response: empty (201)")
#         return web.Response(status=201)

#     except Exception as e:
#         print("❌ Error in /api/messages:", str(e))
#         import traceback; traceback.print_exc()
#         return web.Response(text=f"Error: {str(e)}", status=500)



# app = web.Application()
# app.router.add_post("/api/messages", messages)

# if __name__ == "__main__":
#     web.run_app(app, host="localhost", port=3978)
# import os, json
# import google.generativeai as genai
# from aiohttp import web
# from botbuilder.core import (
#     BotFrameworkAdapterSettings,
#     ConversationState,
#     MemoryStorage,
#     BotFrameworkAdapter,
#     ActivityHandler,
#     TurnContext
# )

# genai.configure(api_key="AIzaSyAkvEzBriFonJMsKQVcDA5SdlnM8std5t0")

             
# # --- Binary Classifier: Emergency Detection ---
# def binary_emergency_check(user_input: str) -> bool:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""    Does this message describe a medical emergency (severe chest pain, difficulty breathing, unconscious, bleeding, stroke, etc.)?

#     Input: "{user_input}"

#     Respond ONLY with:
#     1 → Emergency
#     0 → Not Emergency
#     """
#     response = model.generate_content(prompt)
#     return response.text.strip() == "1"

# # --- Multi-class Classifier ---
# def classify_intent(user_input: str) -> dict:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""
#     Classify into one intent and extract entities.

#     INTENTS: Greeting, CheckSymptoms, BookAppointment, CancelAppointment, Goodbye, OutOfScope
#     ENTITIES: symptom, duration, severity, date, time, doctor

#     Respond only in JSON.

#     User said: "{user_input}"
#     """
#     response = model.generate_content(prompt)
#     try:
#         return json.loads(response.text.strip())
#     except:
#         return {"intent": "OutOfScope", "entities": {}}
      
# # --- Main Handler Function ---
# def handle_user_request(user_text: str):
#     """
#     Orchestrates the classification process.
#     1. Checks for an emergency.
#     2. If not an emergency, classifies the general intent.
#     """
#     print(f"Processing input: '{user_text}'")
    
#     # **Step 1: Prioritize the emergency check**
#     if binary_emergency_check(user_text):
#         print("\n--- RESULT ---")
#         print("Intent: **Emergency**")
#         print("ACTION: Escalate to a human operator or advise calling emergency services immediately.")
#     else:
#         # **Step 2: If it's not an emergency, proceed with normal classification**
#         print("\nNot an emergency. Checking for other intents...")
#         intent_data = classify_intent(user_text)
        
#         print("\n--- RESULT ---")
#         print(f"Intent: **{intent_data.get('intent')}**")
#         print(f"Entities: {intent_data.get('entities', {})}")
#         # Here you would add logic to handle different intents
#         # e.g., if intent_data.get('intent') == 'CheckSymptoms': ...


# # --- Example Usage ---
# print("--- Example 1: Non-Emergency ---")
# handle_user_request("I have a symptoms of headache")

# print("\n" + "="*40 + "\n")

# print("--- Example 2: Emergency ---")
# handle_user_request("I have severe chest pain and I can't breathe")


# # --- LLM Medical Summary ---
# def medical_summary(data: dict) -> str:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""
#     Patient info: {json.dumps(data, indent=2)}

#     Provide:
#     - Possible medical condition (short, in medical terms)
#     - Which specialist doctor to consult
#     - Next-step guidance
#     - Always end with: "⚠️ This is not a medical diagnosis. Please consult a doctor."
#     """
#     response = model.generate_content(prompt)
#     return response.text.strip()

# # --- Questionnaire (example 5 Qs, can be 30+) ---
# QUESTIONS = [
#     "Open a tight or new jar",
#     "Write",
#     "Turn a key",
#     "Prepare a meal",
#     "Carry a shopping bag"
# ]

# OPTIONS = [
#     "1. No Difficulty",
#     "2. Mild Difficulty",
#     "3. Moderate Difficulty",
#     "4. Severe Difficulty",
#     "5. Unable To Do"
# ]

# # --- Bot Logic ---
# # --- Bot Logic with Onboarding ---
# class MedicalBot(ActivityHandler):
#     def __init__(self, conversation_state: ConversationState):
#         self.conversation_state = conversation_state
#         self.state = {
#             "intent": None,
#             "entities": {},
#             "q_index": 0,
#             "answers": {},
#             "user_info": {"name": None, "age": None}
#         }
#         self.greeted = False

#     async def on_message_activity(self, turn_context: TurnContext):
#         user_msg = turn_context.activity.text.strip()

#         # --- Step 1: Emergency check first ---
#         if binary_emergency_check(user_msg):
#             await turn_context.send_activity("🚨 This looks like an emergency. Please call your local emergency number immediately!")
#             self.reset_state()
#             return

#         # --- Step 2: Onboarding Flow (Name + Age) ---
#         if not self.greeted:
#             await turn_context.send_activity(
#                 "👋 Hi, I am NLP for a Medical Clinic to check your health symptoms and suggest a consultant. What is your name?"
#             )
#             self.greeted = True
#             return

#         if self.state["user_info"]["name"] is None:
#             # Save name (strip common phrases like "my name is")
#             name = user_msg.replace("my name is", "").replace("I'm", "").replace("I am", "").strip()
#             self.state["user_info"]["name"] = name
#             await turn_context.send_activity(f"😊 Nice to meet you, {name}!\nNow, could you please tell me your age?")
#             return

#         if self.state["user_info"]["age"] is None:
#             # Save age (basic numeric check)
#             self.state["user_info"]["age"] = user_msg
#             await turn_context.send_activity(
#                 f"✅ Thanks {self.state['user_info']['name']}. I have noted your age as {user_msg}.\n"
#                 "Now, please describe your symptoms or what you’d like help with."
#             )
#             return

#         # --- Step 3: Normal flow (Intent Classification + Questionnaire) ---
#         if not self.state["intent"]:
#             result = classify_intent(user_msg)
#             self.state["intent"] = result["intent"]
#             self.state["entities"] = result.get("entities", {})

#             if self.state["intent"] == "Greeting":
#                 await turn_context.send_activity(f"👋 Hello {self.state['user_info']['name']}! Please describe your symptoms.")
#             elif self.state["intent"] == "CheckSymptoms":
#                 await turn_context.send_activity("🩺 Let's do a short assessment about your daily activities.")
#                 await self.ask_next_question(turn_context)
#             elif self.state["intent"] == "BookAppointment":
#                 await turn_context.send_activity("📅 Sure! When would you like to book the appointment?")
#             elif self.state["intent"] == "CancelAppointment":
#                 await turn_context.send_activity("❌ Okay, which appointment would you like to cancel?")
#             elif self.state["intent"] == "Goodbye":
#                 await turn_context.send_activity("👋 Take care and stay healthy!")
#                 self.reset_state()
#             else:
#                 await turn_context.send_activity("❓ Sorry, I didn’t understand. Can you rephrase?")

#         elif self.state["intent"] == "CheckSymptoms":
#             q_index = self.state["q_index"]
#             self.state["answers"][QUESTIONS[q_index]] = user_msg
#             self.state["q_index"] += 1

#             if self.state["q_index"] < len(QUESTIONS):
#                 await self.ask_next_question(turn_context)
#             else:
#                 # After last question → summary from LLM
#                 summary = medical_summary({
#                     "user": self.state["user_info"],
#                     "entities": self.state["entities"],
#                     "answers": self.state["answers"]
#                 })
#                 await turn_context.send_activity(summary)
#                 self.reset_state()

#     async def ask_next_question(self, turn_context: TurnContext):
#         q_index = self.state["q_index"]
#         question = f"**Question {q_index+1} of {len(QUESTIONS)}:** {QUESTIONS[q_index]}"
#         options_text = "\n".join(OPTIONS)
#         await turn_context.send_activity(f"{question}\n\n{options_text}")

#     def reset_state(self):
#         self.state = {
#             "intent": None,
#             "entities": {},
#             "q_index": 0,
#             "answers": {},
#             "user_info": {"name": None, "age": None}
#         }
#         self.greeted = False

# # --- Web Server Setup ---
# APP_ID = os.environ.get("MicrosoftAppId", "")        # Leave blank for local dev
# APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")

# adapter_settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
# adapter = BotFrameworkAdapter(adapter_settings)``

# memory = MemoryStorage()
# conversation_state = ConversationState(memory)
# bot = MedicalBot(conversation_state)

# async def messages(req: web.Request) -> web.Response:
#     try:
#         body = await req.json()
#         auth_header = req.headers.get("Authorization", "")
#         response = await adapter.process_activity(body, auth_header, bot.on_turn)

#         if response:
#             return web.json_response(data=response.body, status=response.status)
#         return web.Response(status=201)

#     except Exception as e:
#         return web.Response(text=f"Error: {str(e)}", status=500)

# app = web.Application()
# app.router.add_post("/api/messages", messages)

# if __name__ == "__main__":
#     web.run_app(app, host="localhost", port=3978)

import os, json, traceback
import google.generativeai as genai
from aiohttp import web
from botbuilder.core import (
    BotFrameworkAdapterSettings,
    ConversationState,
    MemoryStorage,
    BotFrameworkAdapter,
    ActivityHandler,
    TurnContext
)

# --- Configure Gemini ---
genai.configure(api_key="AIzaSyAkvEzBriFonJMsKQVcDA5SdlnM8std5t0")  # replace with your Gemini key


# --- Emergency Check ---
def binary_emergency_check(user_input: str) -> bool:
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"""Does this message describe a medical emergency 
    (severe chest pain, difficulty breathing, unconscious, bleeding, stroke, etc.)?

    Input: "{user_input}"

    Respond ONLY with:
    1 → Emergency
    0 → Not Emergency
    """
    response = model.generate_content(prompt)
    return response.text.strip() == "1"


# --- Relevance-aware Intent Classifier ---
def classify_intent(user_input: str) -> dict:
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"""
    You are an advanced Natural Language Understanding (NLU) assistant for a medical clinic.

    ### INSTRUCTIONS
    1. First, decide if the user’s input is relevant to a medical clinic context
       (symptoms, appointments, doctors, health-related greetings, etc.).
       - If it is NOT relevant → classify as "OutOfScope" with all entities = null.
    2. If relevant, pick exactly one intent from this list:
       - Greeting
       - BookAppointment
       - CheckSymptoms
       - CancelAppointment
       - Goodbye
       - OutOfScope
    3. Extract entities from the text (if present):
       - symptom (e.g., "headache", "fever", "chest pain")
       - date (specific day like "September 28th", "next Friday")
       - time (like "in the morning", "at 4 PM")
       - relative_date (like "today", "tomorrow", "next week")
    4. If an entity is not mentioned, return null.
    5. Respond ONLY as a JSON object without markdown formatting.

    ### EXAMPLES
    User said: "Hi, I've had a sharp pain in my chest since this morning."
    {{
      "intent": "CheckSymptoms",
      "entities": {{
        "symptom": "sharp pain in my chest",
        "date": "today",
        "time": "this morning",
        "relative_date": "today"
      }}
    }}

    User said: "I need to book an appointment for next Friday."
    {{
      "intent": "BookAppointment",
      "entities": {{
        "symptom": null,
        "date": "next Friday",
        "time": null,
        "relative_date": "next week"
      }}
    }}

    User said: "What are your opening times?"
    {{
      "intent": "OutOfScope",
      "entities": {{
        "symptom": null,
        "date": null,
        "time": null,
        "relative_date": null
      }}
    }}

    ### TASK
    User said: "{user_input}"
    """
    response = model.generate_content(prompt)
    try:
        return json.loads(response.text.strip())
    except:
        return {"intent": "OutOfScope", "entities": {}}


# --- Medical Summary ---
def medical_summary(data: dict) -> str:
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"""
    Patient info: {json.dumps(data, indent=2)}

    Provide:
    - Possible medical condition (short, in medical terms)
    - Which specialist doctor to consult
    - Next-step guidance
    - Always end with: "⚠️ This is not a medical diagnosis. Please consult a doctor."
    """
    response = model.generate_content(prompt)
    return response.text.strip()


# --- Questionnaire ---
QUESTIONS = [
    "Open a tight or new jar",
    "Write",
    "Turn a key",
    "Prepare a meal",
    "Carry a shopping bag"
]

OPTIONS = [
    "1. No Difficulty",
    "2. Mild Difficulty",
    "3. Moderate Difficulty",
    "4. Severe Difficulty",
    "5. Unable To Do"
]


# --- Bot Logic ---
class MedicalBot(ActivityHandler):
    def __init__(self, conversation_state: ConversationState):
        self.conversation_state = conversation_state
        self.state = {
            "intent": None,
            "entities": {},
            "q_index": 0,
            "answers": {},
            "user_info": {"name": None, "age": None}
        }
        self.greeted = False

    async def on_message_activity(self, turn_context: TurnContext):
        user_msg = turn_context.activity.text.strip()
        print(f"🗨️ User said: {user_msg}")

        # --- Emergency check first ---
        if binary_emergency_check(user_msg):
            await turn_context.send_activity("🚨 This looks like an emergency. Please call your local emergency number immediately!")
            self.reset_state()
            return

        # --- Onboarding flow ---
        if not self.greeted:
            await turn_context.send_activity(
                "👋 Hi, I am NLP for a Medical Clinic to check your health symptoms and suggest a consultant. What is your name?"
            )
            self.greeted = True
            return

        if self.state["user_info"]["name"] is None:
            name = user_msg.replace("my name is", "").replace("I'm", "").replace("I am", "").strip()
            self.state["user_info"]["name"] = name
            await turn_context.send_activity(f"😊 Nice to meet you, {name}!\nNow, could you please tell me your age?")
            return

        if self.state["user_info"]["age"] is None:
            self.state["user_info"]["age"] = user_msg
            await turn_context.send_activity(
                f"✅ Thanks {self.state['user_info']['name']}. I have noted your age as {user_msg}.\n"
                "Now, please describe your symptoms or what you’d like help with."
            )
            return

        # --- Intent classification & normal flow ---
        if not self.state["intent"]:
            result = classify_intent(user_msg)
            self.state["intent"] = result["intent"]
            self.state["entities"] = result.get("entities", {})

            if self.state["intent"] == "Greeting":
                await turn_context.send_activity(f"👋 Hello {self.state['user_info']['name']}! Please describe your symptoms.")
            elif self.state["intent"] == "CheckSymptoms":
                await turn_context.send_activity("🩺 Let's do a short assessment about your daily activities.")
                await self.ask_next_question(turn_context)
            elif self.state["intent"] == "BookAppointment":
                await turn_context.send_activity("📅 Sure! When would you like to book the appointment?")
            elif self.state["intent"] == "CancelAppointment":
                await turn_context.send_activity("❌ Okay, which appointment would you like to cancel?")
            elif self.state["intent"] == "Goodbye":
                await turn_context.send_activity("👋 Take care and stay healthy!")
                self.reset_state()
            else:
                await turn_context.send_activity("❓ Sorry, I didn’t understand. Can you rephrase?")

        elif self.state["intent"] == "CheckSymptoms":
            q_index = self.state["q_index"]
            self.state["answers"][QUESTIONS[q_index]] = user_msg
            self.state["q_index"] += 1

            if self.state["q_index"] < len(QUESTIONS):
                await self.ask_next_question(turn_context)
            else:
                summary = medical_summary({
                    "user": self.state["user_info"],
                    "entities": self.state["entities"],
                    "answers": self.state["answers"]
                })
                await turn_context.send_activity(summary)
                self.reset_state()

    async def ask_next_question(self, turn_context: TurnContext):
        q_index = self.state["q_index"]
        question = f"**Question {q_index+1} of {len(QUESTIONS)}:** {QUESTIONS[q_index]}"
        options_text = "\n".join(OPTIONS)
        await turn_context.send_activity(f"{question}\n\n{options_text}")

    def reset_state(self):
        self.state = {
            "intent": None,
            "entities": {},
            "q_index": 0,
            "answers": {},
            "user_info": {"name": None, "age": None}
        }
        self.greeted = False


# --- Web Server Setup ---
APP_ID = os.environ.get("MicrosoftAppId", "")        # blank for local dev
APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")

adapter_settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
adapter = BotFrameworkAdapter(adapter_settings)

memory = MemoryStorage()
conversation_state = ConversationState(memory)
bot = MedicalBot(conversation_state)

# --- Wrapper to ensure state saving ---
async def on_turn(turn_context: TurnContext):
    await bot.on_turn(turn_context)
    await conversation_state.save_changes(turn_context)

# --- Messages endpoint ---
async def messages(req: web.Request) -> web.Response:
    try:
        auth_header = req.headers.get("Authorization", "")
        response = await adapter.process_activity(req, auth_header, on_turn)

        if response:
            return web.json_response(data=response.body, status=response.status)

        return web.Response(status=201)

    except Exception as e:
        print("❌ Error in /api/messages:", str(e))
        traceback.print_exc()
        return web.Response(text=f"Error: {str(e)}", status=500)


# --- Run App ---
app = web.Application()
app.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    web.run_app(app, host="localhost", port=3978)
