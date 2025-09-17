         

import os
from LLMs.intent_evaluator import IntentEvaluator
from LLMs.output_evaluator import OutputEvaluator
from LLMs.response_generator import ResponseGenerator
from dotenv import load_dotenv
from enums import FilePaths

from training_logger import TrainingLogger

load_dotenv(".env")

API_KEY = os.environ.get("OPENAI_API_KEY")                                           
                         
INPUT_TRAINING = False
MAX_RETRIES = 2                        

def main():
    intent_evaluator = IntentEvaluator(api_key=API_KEY)
    response_generator = ResponseGenerator(api_key=API_KEY)
    output_evaluator = OutputEvaluator(api_key=API_KEY)
    training_logger = TrainingLogger(training_enabled=INPUT_TRAINING)

    while True:
        user_text = input("Please type something (or 'quit' to stop): ")

        if user_text.lower() == "quit" or user_text.lower() == "stop" or user_text.lower() == "exit":
            break

        intent_category = intent_evaluator.evaluate_intent(user_text)
        print(f"Evaluated Intent: {intent_category}")

                                      
        training_logger.log_prompt(intent_category.strip('"'), user_text)

        response = response_generator.generate_response(user_text)
        print("\nInitial Chatbot response:", response)

                              
        evaluation = output_evaluator.evaluate_response(user_text, intent_category, response)

        retry_count = 0

        while evaluation.startswith("Not Acceptable") and retry_count < MAX_RETRIES:
            print("\nResponse evaluation:", evaluation)

                                                                           
            correction_prompt = f"Your previous response was deemed unacceptable because: {evaluation[15:]}. Please generate a more appropriate response."

            response = response_generator.generate_response(
                user_text=correction_prompt + "\n\nOriginal Query: " + user_text,
                intent_category=intent_category
            )

            print("\nRegenerated Chatbot response:", response)

            evaluation = output_evaluator.evaluate_response(user_text, scores, is_in_range, intent_category, response)
            retry_count += 1

        if evaluation.startswith("Acceptable"):
            print("\n✅ Final Chatbot Response:", response, "\n")
        else:
            print("\n⚠️ I'm sorry, I Failed to produce an acceptable response after multiple attempts. Please try and rephrase the question better.")

if __name__ == "__main__":
    main()
