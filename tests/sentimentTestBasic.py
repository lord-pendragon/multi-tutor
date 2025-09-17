import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tqdm import tqdm
from enums import FilePaths
from LLMs.CondensedSentimentAnalyzer import initialize, analyze_sentiment
from LLMs.intent_evaluator import IntentEvaluator

from dotenv import load_dotenv
load_dotenv(".env")

API_KEY = os.environ.get("OPENAI_API_KEY")

def run_test_suite(strictness=1.595):
                                                             
    initialize(
        model_path=FilePaths.MODEL_PATH.value,
        dataset_path=FilePaths.PROMPT_DATA.value,                                           
        strictness=strictness
    )

    intent_evaluator = IntentEvaluator(api_key=API_KEY)

    test_file = FilePaths.TEST_DATA_MINI.value
    total = 0
    correct = 0
    sentiment_correct = 0
    mismatches = []
    corr_resp = []

                                       
    with open(test_file, "r", encoding="utf-8") as f:
        total = sum(1 for line in f if line.strip())

    print("Initialization done, beginning test\n")

    with open(test_file, "r", encoding="utf-8") as f:
        for idx, line in enumerate(tqdm(f, total=total, desc="Running Tests"), start=1):
            prompt = line.strip()
            if not prompt:
                continue
            
            scores, is_in_range = analyze_sentiment(prompt)
                                                                                    
                                           

                                                
                                                                
            if is_in_range:
                correct += 1
                corr_resp.append((idx, prompt, is_in_range, scores))
            else:
                                                                       
                mismatches.append((idx, prompt, is_in_range, scores))

                                                             
            if is_in_range:
                sentiment_correct += 1

    accuracy_llm = correct / total * 100
    accuracy_sentiment = sentiment_correct / total * 100

    print(f"📊 Sentiment Accuracy: {accuracy_sentiment:.2f}% ({sentiment_correct}/{total})")
                                                                                

    if mismatches:
        print("\n⚠️ Mismatched Predictions:")
                                                             
        for idx, prompt, is_in_range, scores in mismatches:
                                                                                                                    
            print(f"  Line {idx}: (Sentiment: {'Positive' if is_in_range else 'Negative'}) → {prompt} → {scores}")
    else:
        print("\n🎉 All predictions were correct!")
    
    
    for idx, prompt, is_in_range, scores in corr_resp:
        print(f"  Line {idx}: (Sentiment: {'Positive' if is_in_range else 'Negative'}) → {prompt} → {scores}")


if __name__ == "__main__":
    run_test_suite()