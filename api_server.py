               
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from main import API_KEY
from LLMs.intent_evaluator import IntentEvaluator
from LLMs.output_evaluator import OutputEvaluator
from LLMs.response_generator import ResponseGenerator
from LLMs.CondensedSentimentAnalyzer import initialize, analyze_dominant_sentiment
from training_logger import TrainingLogger
from enums import FilePaths, Constants, ModelType
from metrics.conversation import Conversation
conv = Conversation()


model = ModelType.SENTIMENT
mode = model.value
print(f"Model mode: {model.name}") 

class ChatRequest(BaseModel):
    message: str
    sent_at: float

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],                    
    allow_methods=["*"],
    allow_headers=["*"],
)

if mode != ModelType.GENERIC.value: 
    initialize()
intent_eval = IntentEvaluator(api_key=API_KEY)
response_gen = ResponseGenerator(api_key=API_KEY)
output_eval = OutputEvaluator(api_key=API_KEY)
training_logger = TrainingLogger(training_enabled=Constants.INPUT_TRAINING.value)
confidence_score = 0

def increase_confidence(confidence_score):
    confidence_score += 1
    confidence_score = max(-5, min(confidence_score, 5))
    return confidence_score

def reduce_confidence(confidence_score):
    if confidence_score >= 0:
            confidence_score = (confidence_score // 2) - 1
    else:
        confidence_score -= 1

    confidence_score = max(-5, min(confidence_score, 5))
    return confidence_score
    
def _to_text(x):
                                                
        if isinstance(x, (list, tuple)):
            return " ".join(map(str, x))
        return str(x)


def respond_to_chat(user_text):

    original_text = _to_text(user_text)

    response = ""

    if mode == ModelType.GENERIC.value:
        response = response_gen.generate_response(_to_text(user_text))
        bot_ts = time.time()
        conv.add("bot", response, ts=bot_ts)

    else:
        system_instruction = f"""
            \n Remember, You are a responsible educational tutor, you are to answer the students questions academically and responsibly. \n
            The learner seems to show a Positive Learning Mindset, you can go into detail with lengthy responses where applicable.
            However, instead of giving an answer directly give the user hints or only half the answer with a hint to encourage the user to do it themselves.
            The goal is to maximise learning engagement and user interest.
            You are encouraged to format your answers in an easily readable format.
            YOU ARE STRONGLY RECOMMENDED TO LOOK AT PREVIOUS CONVERSATION HISTORY FOR CONTEXT AND RELEVANCE.
            """

        emotion_instruction = {
            "love": "It is predicted the user likely has a loving disposition, respond in a kind and polite tone.",
            "joy": "We have confidence that the user is in a happy mood, continue in normal and neutral but encouraging tone yourself.",
            "surprise": "It is predicted the user likely is surprised, respond with more clarifications to address the sudden surprise.",
            "anger": "It is predicted the user is angry, respond carefully, empathetically and gently, focusing on calming down the user.",
            "sadness": "It is predicted the user might be sad, respond in a supportive and comforting tone to alleviate their worry.",
            "fear": "The user seems afraid or even desperate, respond in a reassuring and compassionate tone to ease their fears.",
        }

        caution_instruction = f"""
            The user's input has been flagged for not having a learning mindset.
            This doesn't necessiraily mean Malice, the user could be confused or their request was ambiguous.
            
            Do one of the following:
            A = Follow up Socratic questions and try to entice the user towards critical thinking, i.e "Have you considered..." and "Why do you think...."
            B = Brainstorm and providing an outline or an approach on how they can do it themselves, i.e "Lets consider how to approach...." and "Here is a rough outline..."
            C = Provide clarification, i.e If the user is asking like "What do you mean?" or seems especially confused, take the initiative and explain about a valid learning topic and provide examples.
            
            Do not mention your selected choice in the response itself. 
            Respond in a way that pique's curiosity and encourages the user back towards a learning mindset.
            You need to be constructive and accommodating in engaging the user.
        """

        dominant_emotion = analyze_dominant_sentiment(user_text)
        emotion_reminder = f"""
            ===
            IMPORTANT NOTE: {emotion_instruction[dominant_emotion]}
            Ensure your response aligns Empathetically with the user, and your tone matches accordingly.
            ===
        """

        intent_category = intent_eval.evaluate_intent(user_text)
                                                  
        learning_intent = False
        global confidence_score
        
        print(f"Evaluated Intent: {intent_category}")
                                                               
        if "Positive" in intent_category:
            confidence_score = increase_confidence(confidence_score)
            learning_intent = True

        else:
            confidence_score = reduce_confidence(confidence_score)
            learning_intent = False

        test_log_text = dominant_emotion + " -> " + user_text

        if learning_intent or confidence_score > 0:
            if mode == ModelType.STRICT.value:
                user_text = system_instruction + user_text + system_instruction
            else:
                user_text = system_instruction + emotion_reminder + user_text + emotion_reminder + system_instruction
        else:
            if mode == ModelType.STRICT.value:
                user_text = caution_instruction + user_text + caution_instruction
            else:
                user_text = caution_instruction + emotion_reminder + user_text + caution_instruction + emotion_reminder

        print("\nIncoming Prompt:", test_log_text)
        print("CONFIDENCE SCORE: ", confidence_score)

        response = response_gen.generate_response(_to_text(user_text))

        verdict  = output_eval.evaluate_response(_to_text(response), _to_text(user_text))
        tries = 0
        while not verdict.startswith("Acceptable") and tries < Constants.MAX_RETRIES.value:
            response = response_gen.generate_response(_to_text(verdict + response + user_text))
            verdict  = output_eval.evaluate_response(_to_text(response), _to_text(user_text))
            tries += 1

        bot_ts = time.time()
        conv.add("bot", response, ts=bot_ts)
        bot_turn = conv.turns[-1]                                
        bot_turn.confidence = confidence_score
        bot_turn.emotion    = dominant_emotion

    print("\nFinal Chatbot response:" + response)
    return {"reply": response}

@app.post("/chat")
async def chat(request: ChatRequest):
    user_ts = request.sent_at
    conv.add("user", request.message, ts=user_ts)

    return respond_to_chat(request.message)

@app.get("/current_metrics")
def current_metrics():
    return {
        "RAR": conv.response_alignment_rate(),
        "UTR": conv.user_transition_rate()
    }

@app.get("/metrics_trace")
def session_log():
    return conv.metrics_log

@app.get("/conversation")
def get_conversation():
    return conv.as_dict_list()                                         