"""Escreve o que cada fala diz (whisper), para achar palavra comida ou inventada. uso: python confere.py dracula"""
import os, sys, json, re, unicodedata, difflib
os.environ['HF_HOME'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelos')
import librosa, numpy as np, torch
from pathlib import Path
from transformers import WhisperProcessor, WhisperForConditionalGeneration
AQ = Path(__file__).parent; k = sys.argv[1]; D = json.load(open(AQ / 'falas.json', encoding='utf-8'))['personagens'][k]['falas']
N = 'openai/whisper-small'; p = WhisperProcessor.from_pretrained(N); m = WhisperForConditionalGeneration.from_pretrained(N, torch_dtype=torch.float16).to('cuda').eval()
lim = lambda s: re.sub(r'[^a-z ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
R = []; tx = lambda w: p.batch_decode(m.generate(p(w, sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16), language='pt', task='transcribe', max_new_tokens=100), skip_special_tokens=True)[0].strip()
for f in sorted((AQ / 'saida').glob('ref_*.wav')) + [AQ / 'saida/base.wav']: print('F', f.stem, tx(librosa.load(f, sr=16000)[0]), sep='|', flush=True)
for f in sorted((AQ / 'saida').glob(k + '_' + (sys.argv[2] if len(sys.argv) > 2 else '*') + '_*.wav')):
    _, loc, n, s = f.stem.split('_'); w, _ = librosa.load(f, sr=16000); a = p(w, sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16)
    t = p.batch_decode(m.generate(a, language='pt', task='transcribe'), skip_special_tokens=True)[0].strip()
    c = librosa.effects.trim(w, top_db=35)[0]; f0 = librosa.pyin(c, fmin=45, fmax=300, sr=16000)[0]
    R.append([loc, n, s, round(difflib.SequenceMatcher(None, lim(D[n][0]), lim(t)).ratio(), 2), round(len(c) / 16000, 1), int(np.nanmedian(f0)) if np.isfinite(f0).any() else 0, t]); print('F', *R[-1], sep='|', flush=True)
json.dump(R, open(AQ / f'saida/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False)
