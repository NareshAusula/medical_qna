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
# genai.configure(api_key=" ")  # replace with your Gemini key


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


# # --- Relevance-aware Intent Classifier ---
# def classify_intent(user_input: str) -> dict:
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"""
#     You are an advanced Natural Language Understanding (NLU) assistant for a medical clinic.

#     ### INSTRUCTIONS
#     1. First, decide if the user’s input is relevant to a medical clinic context
#        (symptoms, appointments, doctors, health-related greetings, etc.).
#        - If it is NOT relevant → classify as "OutOfScope" with all entities = null.
#     2. If relevant, pick exactly one intent from this list:
#        - Greeting
#        - BookAppointment
#        - CheckSymptoms
#        - CancelAppointment
#        - Goodbye
#        - OutOfScope
#     3. Extract entities from the text (if present):
#        - symptom (e.g., "headache", "fever", "chest pain")
#        - date (specific day like "September 28th", "next Friday")
#        - time (like "in the morning", "at 4 PM")
#        - relative_date (like "today", "tomorrow", "next week")
#     4. If an entity is not mentioned, return null.
#     5. Respond ONLY as a JSON object without markdown formatting.

#     ### EXAMPLES
#     User said: "Hi, I've had a sharp pain in my chest since this morning."
#     {{
#       "intent": "CheckSymptoms",
#       "entities": {{
#         "symptom": "sharp pain in my chest",
#         "date": "today",
#         "time": "this morning",
#         "relative_date": "today"
#       }}
#     }}

#     User said: "I need to book an appointment for next Friday."
#     {{
#       "intent": "BookAppointment",
#       "entities": {{
#         "symptom": null,
#         "date": "next Friday",
#         "time": null,
#         "relative_date": "next week"
#       }}
#     }}

#     User said: "What are your opening times?"
#     {{
#       "intent": "OutOfScope",
#       "entities": {{
#         "symptom": null,
#         "date": null,
#         "time": null,
#         "relative_date": null
#       }}
#     }}

#     ### TASK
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
#         print(f"🗨️ User said: {user_msg}")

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

# # --- Wrapper to ensure state saving ---
# async def on_turn(turn_context: TurnContext):
#     await bot.on_turn(turn_context)
#     await conversation_state.save_changes(turn_context)

# # --- Messages endpoint ---
# async def messages(req: web.Request) -> web.Response:
#     try:
#         auth_header = req.headers.get("Authorization", "")
#         response = await adapter.process_activity(req, auth_header, on_turn)

#         if response:
#             return web.json_response(data=response.body, status=response.status)

#         return web.Response(status=201)

#     except Exception as e:
#         print("❌ Error in /api/messages:", str(e))
#         traceback.print_exc()
#         return web.Response(text=f"Error: {str(e)}", status=500)


# # --- Run App ---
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


# --- Intent + Response Generator ---
def analyze_and_respond(user_input: str) -> dict:
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"""
    You are an advanced NLU assistant for a medical clinic.

    ### INSTRUCTIONS
    1. Always classify the input into one of these intents:
       - Greeting
       - CheckSymptoms
       - BookAppointment
       - CancelAppointment
       - Goodbye
       - OutOfScope
    2. If the input describes any health issue, symptom, pain, or body problem,
       → classify as **CheckSymptoms** (even if phrasing is unusual).
    3. If the input asks for booking → **BookAppointment**.
    4. If the input asks for cancelling → **CancelAppointment**.
    5. If the input is a hello/hi → **Greeting**.
    6. If the input is goodbye/bye → **Goodbye**.
    7. Only if unrelated to health/appointments → **OutOfScope**.
    8. Extract entities if mentioned:
       - symptom
       - date
       - time
       - relative_date
    9. Generate a natural bot reply string.

    Return only JSON.

    ### EXAMPLES
    User: "Hi there"
    {{
      "intent": "Greeting",
      "entities": {{
        "symptom": null, "date": null, "time": null, "relative_date": null
      }},
      "response": "Hello! How can I help you today?"
    }}

    User: "My head feels heavy and I can't sleep"
    {{
      "intent": "CheckSymptoms",
      "entities": {{
        "symptom": "head feels heavy and can't sleep",
        "date": null, "time": null, "relative_date": null
      }},
      "response": "I’m sorry you’re experiencing that. Let’s do a quick check to understand your symptoms better."
    }}

    User: "Book me with Dr. Smith tomorrow morning"
    {{
      "intent": "BookAppointment",
      "entities": {{
        "symptom": null, "date": "tomorrow", "time": "morning", "relative_date": "tomorrow"
      }},
      "response": "Sure, I can help schedule you with Dr. Smith tomorrow morning."
    }}

    User: "Cancel my appointment on Tuesday"
    {{
      "intent": "CancelAppointment",
      "entities": {{
        "symptom": null, "date": "Tuesday", "time": null, "relative_date": "next week"
      }},
      "response": "Okay, I’ll cancel your appointment on Tuesday."
    }}

    User: "Bye, talk to you later"
    {{
      "intent": "Goodbye",
      "entities": {{
        "symptom": null, "date": null, "time": null, "relative_date": null
      }},
      "response": "Goodbye! Take care and stay healthy."
    }}

    User: "Who won the cricket match?"
    {{
      "intent": "OutOfScope",
      "entities": {{
        "symptom": null, "date": null, "time": null, "relative_date": null
      }},
      "response": "Sorry, I can only help with health-related queries or appointments."
    }}

    ### TASK
    User: "{user_input}"
    """
    response = model.generate_content(prompt)

    # --- Fallback if parsing fails ---
    try:
        return json.loads(response.text.strip())
    except:
        return {
            "intent": "CheckSymptoms",  # default assumption
            "entities": {
                "symptom": user_input,
                "date": None,
                "time": None,
                "relative_date": None
            },
            "response": "Thanks for sharing. Let’s go through a quick symptom assessment."
        }


# --- Medical Summary ---
def medical_summary(data: dict) -> str:
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"""
    Patient info: {json.dumps(data, indent=2)}

    ### INSTRUCTIONS
    - Always prioritize the patient's stated symptoms (from "entities.symptom") as the main concern.
    - Use questionnaire answers only as supporting context.
    - If symptom = "headache", the condition should focus on neurological/general practitioner, not unrelated hand/arm weakness.
    - Provide:
      1. Possible medical condition (short, in medical terms)
      2. Which specialist doctor to consult
      3. Next-step guidance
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

        # --- Intent classification & response ---
        if not self.state["intent"]:
            result = analyze_and_respond(user_msg)
            self.state["intent"] = result["intent"]
            self.state["entities"] = result.get("entities", {})
            reply = result.get("response", "❓ Sorry, I didn’t understand.")
            await turn_context.send_activity(reply)

            if self.state["intent"] == "CheckSymptoms":
                await turn_context.send_activity("🩺 Let's do a short assessment about your daily activities.")
                await self.ask_next_question(turn_context)
            elif self.state["intent"] == "Goodbye":
                self.reset_state()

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
