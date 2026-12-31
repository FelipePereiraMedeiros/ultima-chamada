"""Interpretacao: muitas tomadas com intensidade alta; confere o texto e mede quanto o tom varia. uso: python paixao.py dracula nobre"""
import sys, json, re, unicodedata, difflib
from vozes import *
k, loc = sys.argv[1:3]; m = modelo(); sr = m.sr; (AQ / 'paixao').mkdir(exist_ok=True)
from transformers import WhisperProcessor, WhisperForConditionalGeneration
N = 'openai/whisper-small'; p = WhisperProcessor.from_pretrained(N); h = WhisperForConditionalGeneration.from_pretrained(N, torch_dtype=torch.float16).to('cuda').eval()
lim = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
TX = dict(escolha='Boa noite... A mesa está posta, para dois!', inicio='Séculos de espera! O que é mais uma noite?', golpe='Ajoelhe-se!', magia='O sangue... me obedece!', dano='Mas que insolência!', abate='Durma! Eu invejo você.', morte='Enfim... o silêncio...', vitoria='Desperte, meu amor! O castelo não está mais vazio!')
import parselmouth as pm; R = []
for n, t in TX.items():
    for i, (e, c, tp) in enumerate([(.8, .3, .8), (1.1, .3, .8), (1.4, .25, .8), (1.1, .5, .9)] * 4):
        torch.manual_seed(500 + i); w = m.generate(t, language_id='pt', audio_prompt_path=str(AQ / f'saida/ref_{loc}.wav'), exaggeration=e, cfg_weight=c, temperature=tp)[0].numpy(); f = AQ / f'paixao/{k}_{loc}_{n}_{i:02d}.wav'; sf.write(f, w, sr)
        a = p(librosa.resample(w, orig_sr=sr, target_sr=16000), sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16); x = p.batch_decode(h.generate(a, language='pt', task='transcribe', max_new_tokens=80), skip_special_tokens=True)[0].strip()
        s = pm.Sound(np.float64(w), sr); q = s.to_pitch(None, 60, 450).selected_array['frequency']; q = 12 * np.log2(q[q > 0] / 100) if (q > 0).sum() > 5 else np.zeros(2); I = s.to_intensity(80).values[0]; I = I[I > I.max() - 30]
        R.append(dict(fala=n, i=i, e=e, certo=round(difflib.SequenceMatcher(None, lim(t), lim(x)).ratio(), 2), tom=round(float(100 * 2 ** (np.median(q) / 12))), varia=round(float(np.percentile(q, 90) - np.percentile(q, 10)), 1), forca=round(float(I.std()), 1), dur=round(len(w) / sr, 1), ouvi=x)); print('P', *R[-1].values(), sep='|', flush=True); json.dump(R, open(AQ / 'paixao/notas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('PRONTO')
