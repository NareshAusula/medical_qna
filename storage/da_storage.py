from botbuilder.core import ConversationState, UserState, MemoryStorage

memory = MemoryStorage()
conversation_state = ConversationState(memory)
user_state = UserState(memory)

# Bot instance
bot = MedicalBot(conversation_state, user_state)
