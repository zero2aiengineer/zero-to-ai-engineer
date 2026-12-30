"""Real local speech-to-text with an open Whisper checkpoint (See and Hear #6).

Reads the checkpoint name from STT_MODEL (run.sh sets openai/whisper-tiny) and
loads it from the local Hugging Face cache only (HF_HUB_OFFLINE=1). CPU, greedy.
"""
import os
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from transformers.utils import logging
from lab import load

logging.disable_progress_bar()            # keep the REPL output clean
NAME = os.environ["STT_MODEL"]            # openai/whisper-tiny here
PROC = WhisperProcessor.from_pretrained(NAME)
MODEL = WhisperForConditionalGeneration.from_pretrained(NAME).eval()


def transcribe(path):
    sr, x = load(path)
    f = PROC(x / 32768, sampling_rate=sr,
             return_tensors="pt").input_features
    ids = MODEL.generate(f, language="en")
    return PROC.batch_decode(ids,
               skip_special_tokens=True)[0].strip()
