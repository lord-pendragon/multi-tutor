import torch.nn.functional as F
import pandas as pd
import numpy as np
from scipy.stats import zscore
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from enums import FilePaths

                              
                            
                              
model = None
tokenizer = None
original_df = None                                                                
current_min_max = None                                                                               

                              
                  
                              
def _appsoftmax(inp_res):
    """
    Converts model logits to a list of emotion-probability dictionaries.
    """
    probs = F.softmax(inp_res.logits, dim=1).detach().numpy()
    labels = ["sadness", "joy", "love", "anger", "fear", "surprise"]
                                                                                    
    return [{label: float(score)} for label, score in zip(labels, probs[0])]

def _sentiment(text):
    """
    Runs DistilBERT-based sentiment analysis on a single text.
    Returns a list of {emotion: probability} dictionaries.
    """
    tokens = tokenizer.encode(text, return_tensors='pt')
    result = model(tokens)
    return _appsoftmax(result)

                              
                         
                              

def initialize(model_path=FilePaths.MODEL_PATH.value):
    """
    Loads model/tokenizer, reads dataset, runs sentiment on each line (no rolling memory),
    stores all results in original_df, and sets the default current_min_max (either
    the raw min-max or strictly filtered if `strictness` is provided).
    
    Call this once at the start of the application.
    """
    global model, tokenizer
    
    print("Loading model and tokenizer")

                                 
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path)

def analyze_dominant_sentiment(
    input_text: str,
):
    """
    Parameters
    ----------
    input_text : str
        Text to analyse.

    Returns
    -------
    dominant_emotion : str
        Highest-scoring label.
    second_emotion : str | None
        Second-highest label (None if <2 emotions).
    emotions_dict : dict[str, float]
        Flattened distribution, e.g. {"sadness": 0.12, "joy": 0.50, …}.
    """

                                                   
    raw = _sentiment(input_text)                                   
    emotions_dict = {k: v for d in raw for k, v in d.items()}

                                  
    ordered = sorted(emotions_dict.items(), key=lambda kv: kv[1], reverse=True)
    dominant_emotion = ordered[0][0] if ordered else None
    second_emotion  = ordered[1][0] if len(ordered) > 1 else None

    return dominant_emotion
