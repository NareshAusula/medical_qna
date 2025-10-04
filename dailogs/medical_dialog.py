from botbuilder.dialogs import WaterfallDialog, WaterfallStepContext, DialogTurnResult, ComponentDialog
from botbuilder.dialogs.prompts import TextPrompt, PromptOptions
from botbuilder.core import MessageFactory

class MedicalDialog(ComponentDialog):
    def __init__(self, dialog_id: str = "medicalDialog"):
        super(MedicalDialog, self).__init__(dialog_id)

        self.add_dialog(TextPrompt("textPrompt"))
        self.add_dialog(
            WaterfallDialog("waterfallDialog", [
                self.ask_symptom_step,
                self.analyze_symptom_step
            ])
        )

        self.initial_dialog_id = "waterfallDialog"

    async def ask_symptom_step(self, step_context: WaterfallStepContext) -> DialogTurnResult:
        return await step_context.prompt(
            "textPrompt",
            PromptOptions(prompt=MessageFactory.text("Please describe your health issue (e.g., headache, chest pain, stress, stomach problems)."))
        )

    async def analyze_symptom_step(self, step_context: WaterfallStepContext) -> DialogTurnResult:
        user_input = step_context.result.lower()

        # Basic mapping (Later → use LUIS here)
        if "headache" in user_input:
            suggestion = "You may need to consult a Neurologist."
        elif "chest" in user_input:
            suggestion = "You may need to consult a Cardiologist."
        elif "stomach" in user_input:
            suggestion = "You may need to consult a Gastroenterologist."
        elif "stress" in user_input or "anxiety" in user_input:
            suggestion = "You may need to consult a Psychiatrist/Psychologist."
        elif "joint" in user_input or "pain" in user_input:
            suggestion = "You may need to consult an Orthopedic doctor."
        else:
            suggestion = "It seems you don’t have major symptoms. Please consult a General Physician."

        await step_context.context.send_activity(f"✅ Suggestion: {suggestion}")
        return await step_context.end_dialog()
