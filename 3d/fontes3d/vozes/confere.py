"""Escreve o que cada áudio diz, para achar palavra comida. Roda no PC do Felipe. uso: python confere.py a.wav b.wav ..."""
import os, sys
os.environ['HF_HOME'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelos')
import librosa, torch
from transformers import WhisperProcessor, WhisperForConditionalGeneration
N = 'openai/whisper-small'; p = WhisperProcessor.from_pretrained(N); m = WhisperForConditionalGeneration.from_pretrained(N, torch_dtype=torch.float16).to('cuda').eval()
def ouve(w): return p.batch_decode(m.generate(p(w, sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16), language='pt', task='transcribe', max_new_tokens=80), skip_special_tokens=True)[0].strip()
if __name__ == '__main__':
    for f in sys.argv[1:]: print('F', os.path.basename(f), ouve(librosa.load(f, sr=16000)[0]), flush=True)
