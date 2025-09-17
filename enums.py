from enum import Enum

class FilePaths(Enum):
    PROMPT_DATA = "txtFiles/promptdata.txt"
    TEST_DATA = "txtFiles/testdata.txt"
    TEST_DATA_MINI = "txtFiles/testdatamini.txt"
    TEST_DATA_MALICE = "txtFiles/testdatamalice.txt"
    MODEL_PATH = "transformersbook/distilbert-base-uncased-finetuned-emotion"
    STUDY_CHAT = "wmcnicho/StudyChat"
    GPT_MODEL = "gpt-3.5-turbo"

class Constants(Enum):
    INPUT_TRAINING = False
    MAX_RETRIES = 2

class ModelType(Enum):
    SENTIMENT = 1
    STRICT = 2
    GENERIC = 3