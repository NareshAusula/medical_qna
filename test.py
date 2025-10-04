import asyncio
from aiohttp import web
from botbuilder.core import BotFrameworkAdapter, BotFrameworkAdapterSettings, TurnContext
from botbuilder.schema import Activity, ActivityTypes
from dailogs.medical_dialog import MedicalDialog

APP_ID = ""  # For testing in Emulator, keep empty
APP_PASSWORD = ""

# Configure Adapter
adapter_settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
adapter = BotFrameworkAdapter(adapter_settings)

# Simple state for storing user answers
user_state = {}

# Our bot logic
async def on_message_activity(turn_context: TurnContext):
    user_id = turn_context.activity.from_property.id
    text = turn_context.activity.text.strip().lower()

    # Initialize user questionnaire state
    if user_id not in user_state:
        user_state[user_id] = {"step": 0, "answers": {}}
        await turn_context.send_activity("Hi! I'm your medical assistant bot. Let's start a quick health checkup.")
        await turn_context.send_activity("Q1: What is your age?")
        return

    step = user_state[user_id]["step"]

    # Store answers & move forward
    if step == 0:
        user_state[user_id]["answers"]["age"] = text
        await turn_context.send_activity("Q2: Do you have any existing medical conditions? (yes/no)")
        user_state[user_id]["step"] += 1

    elif step == 1:
        user_state[user_id]["answers"]["conditions"] = text
        await turn_context.send_activity("Q3: Are you currently experiencing fever or cough? (yes/no)")
        user_state[user_id]["step"] += 1

    elif step == 2:
        user_state[user_id]["answers"]["symptoms"] = text
        answers = user_state[user_id]["answers"]

        # Give a basic suggestion
        if answers["symptoms"] == "yes":
            suggestion = "You should consult a doctor soon."
        else:
            suggestion = "Everything seems normal, but regular checkups are recommended."

        await turn_context.send_activity(
            f"Thanks! Here’s a quick summary:\n"
            f"- Age: {answers['age']}\n"
            f"- Conditions: {answers['conditions']}\n"
            f"- Symptoms: {answers['symptoms']}\n\n"
            f"👉 Suggestion: {suggestion}"
        )
        user_state.pop(user_id)  # Reset for next session

# Incoming requests from Emulator
async def messages(req: web.Request) -> web.Response:
    body = await req.json()
    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")
    response = await adapter.process_activity(activity, auth_header, on_message_activity)
    if response:
        return web.Response(status=response.status)
    return web.Response(status=201)

app = web.Application()
app.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    try:
        web.run_app(app, host="localhost", port=3978)
    except Exception as error:
        raise error
