                    
from enums import FilePaths

class TrainingLogger:
    def __init__(self, training_enabled=True):
        self.training_enabled = training_enabled
        self.files = {
            "Major Positive": FilePaths.PROMPT_DATA,
            "Minor Positive": FilePaths.TEST_DATA,
            "Minor Negative": FilePaths.TEST_DATA_MALICE,
            "Major Negative": FilePaths.TEST_DATA_MALICE,
        }

    def log_prompt(self, intent_category, user_text):
        if not self.training_enabled:
            return                                              

        filename = self.files.get(intent_category).value
        if filename:
            with open(filename, 'a', encoding='utf-8') as f:
                f.write(user_text.strip() + "\n")
