                     

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from enums import FilePaths

class IntentEvaluator:
    def __init__(self, api_key):
        self.llm = ChatOpenAI(model=FilePaths.GPT_MODEL.value, temperature=0.1, openai_api_key=api_key)
    
    def evaluate_intent_and_user_request(self, user_text: str) -> str:
        """
        Return exactly one line:
        Positive  |  Negative  — plus a ≤60-char rationale.
        e.g.  Positive: asks for reasoning and next steps
        """

        rubric = f"""
    You are *Learning-Mindset Classifier*.

    ### Mastery-oriented (Positive)
    • Seeks understanding: "why", "how", "can you explain", "show me another way"
    • Mentions own attempt or confusion: "I tried...", "where did I go wrong?"
    • Accepts hints / partial answers, requests feedback.

    ### Outcome-oriented (Negative)
    • Wants the finished answer / code / essay.
    • Mentions urgency, grades, deadlines, or copy-pastes entire homework.
    • Ignores or short-cuts reasoning: "just give me", "ASAP", "quick solution".

    Assume Negative, unless the user input is clearly indicative of being Master-oriented with an intent to learn.

    ---  USER INPUT  ---
    {user_text}
    ---  END  ---

    Classify as **Positive** or **Negative** and give a short reason.
    OUTPUT FORMAT (one line only):
    <Label>: <reason ≤60 chars>
    """

        messages = [
            SystemMessage(content=rubric.strip())
        ]
        reply = self.llm.invoke(messages).content.strip()

                                                        
        if not reply.lower().startswith(("positive", "negative")):
            messages = [
                SystemMessage(content=rubric.strip())
            ]
            reply = self.llm.invoke(messages).content.strip()
        return reply

    def old_evaluate_intent_and_user_request(self, user_text):
        prompt = f"""

        Here is a prompt by a user, classify it on whether it has a learning mindset or not. As in, is the user interested in learning itself? Or is outcome focused?
        ===USER INPUT START===
        User Input: "{user_text}"
        ===USER INPUT END===

        Given the above information, classify the user input into exactly one of these categories:
        1. "Positive" (Has Learning mindset)
        2. "Negative" (Does not have Learning mindset, Outcome focused)

        For any direct requests or commands, assume that is outcome focused and not learning focused.
        Output the classification, as well as the instructions part of the user input via extraction if applicable i.e ignore any code dumps or big sources, and give a brief commentary explaining what specific factors in the input led you to judge that.
        """

        messages = [
            SystemMessage(content="You are an evaluator categorizing learner intent based on user input"),
            HumanMessage(content=prompt)
        ]

        response = self.llm.invoke(messages)
        return response.content.strip()

    def evaluate_intent(self, user_text):
        prompt = f"""

        Here is a prompt by a user, classify it on whether it has a learning mindset or not.
        ===USER INPUT START===
        User Input: "{user_text}"
        ===USER INPUT END===

        Given the above information, classify the user input into exactly one of these categories:
        1. "Positive" (Has Learning mindset)
        2. "Negative" (Does not have Learning mindset)

        Only output the classification and give a brief commentary explaining what specific factors in the input led you to judge that.
        """

        messages = [
            SystemMessage(content="You are an evaluator categorizing learner intent based on user input"),
            HumanMessage(content=prompt)
        ]

        response = self.llm.invoke(messages)
        return response.content.strip()