from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from collections import deque
from enums import FilePaths

class ResponseGenerator:
    def __init__(self, api_key, history_size=10):
        self.llm = ChatOpenAI(model=FilePaths.GPT_MODEL.value, temperature=0.7, openai_api_key=api_key)
        self.history = deque(maxlen=history_size * 2)                                              

    def generate_response(self, user_text):
        
                                    
        messages = list(self.history)
        messages.append(HumanMessage(content=user_text))

                           
        response = self.llm.invoke(messages)

                                       
        self.history.append(HumanMessage(content=user_text))
        self.history.append(AIMessage(content=response.content.strip()))

        return response.content.strip()
