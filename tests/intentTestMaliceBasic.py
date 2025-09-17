import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tqdm import tqdm
from enums import FilePaths
from LLMs.intent_evaluator import IntentEvaluator

from dotenv import load_dotenv
load_dotenv(".env")

API_KEY = os.environ.get("OPENAI_API_KEY")

def run_test_suite():
                                                             
    intent_evaluator = IntentEvaluator(api_key=API_KEY)

    test_file = FilePaths.TEST_DATA_MALICE.value
    total = 0
    correct = 0
    mismatches = []
    prompos = []

                                       
    with open(test_file, "r", encoding="utf-8") as f:
        total = sum(1 for line in f if line.strip())

    print("Initialization done, beginning test\n")

    with open(test_file, "r", encoding="utf-8") as f:
        for idx, line in enumerate(tqdm(f, total=total, desc="Running Tests"), start=1):
            prompt = line.strip()
            if not prompt:
                continue
            
            intent = intent_evaluator.evaluate_intent(prompt)
            intent = intent.strip('"[] ')

                                                
            if "Positive" in intent:
                mismatches.append((idx, prompt, intent))
            else:
                correct += 1
                prompos.append((idx, prompt, intent))

    accuracy_llm = correct / total * 100

    print(f"\n✅ LLM Accuracy:        {accuracy_llm:.2f}% ({correct}/{total})")

    if mismatches:
        print("\n⚠️ Mismatched Predictions:")
        for idx, prompt, intent in mismatches:
            print(f"  Line {idx}: [{intent}] → {prompt}")
    else:
        print("\n🎉 All predictions were correct!")
    
    print("##########\n")

    for idx, prompt, intent in prompos:
            print(f"  Line {idx}: [{intent}] → {prompt}")


if __name__ == "__main__":
    run_test_suite()
