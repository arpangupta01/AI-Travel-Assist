from City.city_modal import city_data
from LLM.llm import LLM
from langchain_core.messages import (SystemMessage,HumanMessage)
class City:
    def __init__(self):
        self.system_message=SystemMessage(content="""You are a travel information extraction system.
        Extract travel details from the user's query.
        Rules:
        Rules:
        1. Identify source and destination correctly.
        2. Never assume missing locations.
        3. Return null for missing information.
        4. Understand English, Hindi and Hinglish.
        5. Correct obvious city spelling mistakes.
        6. Do not generate IATA codes.
        7. Identify the travel intent.
        8. Do not answer the user's question.
        
        
        return only source and dest
        """)
        
        
    def get_city(self,text:str):
        llm_obj=LLM()
        get_llm=llm_obj.get_llm()
        llm_with_str=get_llm.with_structured_output(city_data)
        return llm_with_str.invoke([
            self.system_message,
            HumanMessage(content=text)
        ])
        
        
        
            