"""Troca a voz de uma gravacao atuada pela do personagem, com o ritmo e as pausas de quem atuou. uso: python atua.py atuacao.wav nobre"""
import sys, librosa
from vozes import *
from chatterbox.models.s3tokenizer import S3_SR
arq, loc = sys.argv[1:3]; g = S3Gen(); g.load_state_dict(torch.load(baixa(P, 's3gen_v3.pt'), weights_only=True), strict=False); g.to(dev).eval(); from chatterbox.models.s3gen import S3GEN_SR
import inspect; print('F', inspect.signature(g.inference), flush=True); (AQ / 'atua').mkdir(exist_ok=True)
w16 = librosa.load(AQ / arq, sr=S3_SR)[0]
from transformers import WhisperProcessor, WhisperForConditionalGeneration
N = 'openai/whisper-small'; p = WhisperProcessor.from_pretrained(N); h = WhisperForConditionalGeneration.from_pretrained(N, torch_dtype=torch.float16).to('cuda').eval()
def ouve(w): return p.batch_decode(h.generate(p(w, sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16), language='pt', task='transcribe', max_new_tokens=100), skip_special_tokens=True)[0].strip()
print('F original', ouve(w16), flush=True)
from glob import glob
refs = {loc: AQ / f'saida/ref_{loc}.wav', 'paixao': AQ / 'paixao/dracula_nobre_vitoria_06.wav'}
import parselmouth as pm
with torch.inference_mode():
    for semi in (0, -3, -5):       # aproximar a altura de quem atuou da do personagem ajuda a trocar so o timbre
        x = pm.praat.call(pm.Sound(np.float64(w16), 16000), 'Change gender', 65, 500, 1.0 if semi == 0 else 2 ** (semi / 36), 0, 2 ** 0, 1.0).values[0].astype(np.float32) if semi else w16
        tk, _ = g.tokenizer(torch.from_numpy(x).float().to(dev)[None])
        for r, f in refs.items():
            d = g.embed_ref(librosa.load(f, sr=S3GEN_SR)[0][:10 * S3GEN_SR], S3GEN_SR, device=dev)
            for s in range(12):
                torch.manual_seed(s); o, _ = g.inference(speech_tokens=tk, ref_dict=d); o = o.squeeze(0).float().cpu().numpy(); n = f'{r}_{abs(semi)}_{s}'; sf.write(AQ / f'atua/{n}.wav', o, S3GEN_SR); print('F', n, round(len(o) / S3GEN_SR, 2), ouve(librosa.resample(o, orig_sr=S3GEN_SR, target_sr=16000)), flush=True)
print('PRONTO')
