"""Vozes da Ultima Chama. Sem gravacao de ninguem: parte da voz de fabrica do Chatterbox, muda altura e corpo, e usa isso como referencia de um locutor novo.
uso: python vozes.py ref  |  python vozes.py falas dracula"""
import os, sys, json, time
os.environ['HF_HOME'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelos')
import numpy as np, torch, librosa, soundfile as sf
from pathlib import Path
from huggingface_hub import hf_hub_download as baixa
from safetensors.torch import load_file
import chatterbox.mtl_tts as M
from chatterbox.models.t3 import T3
from chatterbox.models.t3.modules.t3_config import T3Config
from chatterbox.models.s3gen import S3Gen
from chatterbox.models.voice_encoder import VoiceEncoder
from chatterbox.models.tokenizers import MTLTokenizer
AQ = Path(__file__).parent; B, P = 'ResembleAI/chatterbox', 'ResembleAI/Chatterbox-Multilingual-pt-br'; dev = 'cuda'
def modelo():
    ve = VoiceEncoder(); ve.load_state_dict(torch.load(baixa(B, 've.pt'), weights_only=True)); ve.to(dev).eval()
    t3 = T3(T3Config.multilingual()); st = load_file(baixa(P, 't3_pt_br.safetensors')); st = st['model'][0] if 'model' in st else st; t3.load_state_dict(st); t3.to(dev).eval()
    g = S3Gen(); r = g.load_state_dict(torch.load(baixa(P, 's3gen_v3.pt'), weights_only=True), strict=False); print('s3gen', r, flush=True); g.to(dev).eval()
    tk = MTLTokenizer(baixa(P, 'grapheme_mtl_merged_expanded_v1.json')); c = M.Conditionals.load(baixa(B, 'conds.pt'), map_location=dev).to(dev)
    return M.ChatterboxMultilingualTTS(t3, g, ve, tk, dev, conds=c)
def corpo(w, sr, formante, altura, melodia, calma):
    """formante <1: garganta maior; altura: tom central em Hz; melodia: quanto o tom sobe e desce; calma >1: mais devagar. Praat preserva a fala"""
    import parselmouth as pm; o = pm.praat.call(pm.Sound(np.float64(w), sr), 'Change gender', 75, 500, formante, altura, melodia, calma); o.scale_peak(.9); return o.values[0]
if __name__ == '__main__':
    m = modelo(); sr = m.sr; (AQ / 'saida').mkdir(exist_ok=True); D = json.load(open(AQ / 'falas.json', encoding='utf-8'))
    if sys.argv[1] == 'ref':
        torch.manual_seed(3); w = m.generate(D['texto_ref'], language_id='pt', exaggeration=.45, cfg_weight=.5)[0].numpy(); sf.write(AQ / 'saida/base.wav', w, sr)
        for k, v in D['locutores'].items(): sf.write(AQ / f'saida/ref_{k}.wav', corpo(w, sr, *v), sr); print(k, flush=True)
    else:
        k = sys.argv[2]
        for loc in D['personagens'][k]['locutor']:
            for n, (t, e, c, tp) in D['personagens'][k]['falas'].items():
                for s in range(D['tomadas']):
                    torch.manual_seed(100 + s); t0 = time.time(); w = m.generate(t, language_id='pt', audio_prompt_path=str(AQ / f'saida/ref_{loc}.wav'), exaggeration=e, cfg_weight=c, temperature=tp)[0].numpy(); sf.write(AQ / f'saida/{k}_{loc}_{n}_{s}.wav', w, sr); print(loc, n, s, round(len(w) / sr, 2), 's em', round(time.time() - t0, 1), flush=True)
    print('PRONTO', round(torch.cuda.max_memory_allocated() / 1e9, 2), 'GB')
