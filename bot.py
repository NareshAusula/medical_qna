from botbuilder.core import ActivityHandler, TurnContext, ConversationState, UserState
from botbuilder.dialogs import DialogSet, DialogTurnStatus
from dialogs.medical_dialog import MedicalDialog

class MedicalBot(ActivityHandler):
    def __init__(self, conversation_state: ConversationState, user_state: UserState):
        self.conversation_state = conversation_state
        self.user_state = user_state
        self.dialogs = DialogSet(conversation_state.create_property("DialogState"))
        self.dialogs.add(MedicalDialog())

    async def on_message_activity(self, turn_context: TurnContext):
        dialog_context = await self.dialogs.create_context(turn_context)
        results = await dialog_context.continue_dialog()

        if results.status == DialogTurnStatus.Empty:
            await dialog_context.begin_dialog("medicalDialog")

        await self.conversation_state.save_changes(turn_context)
        await self.user_state.save_changes(turn_context)
