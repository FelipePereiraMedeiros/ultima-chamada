"""Teste: fala atuada por homem, timbre de mulher. Entregar a fala sem mexer no tom antes: subir altura ou formante na entrada embola as palavras. A altura final vem da referencia"""
import sys, librosa
from vozes import *
import parselmouth as pm
from chatterbox.models.s3gen import S3GEN_SR
g = S3Gen(); g.load_state_dict(torch.load(baixa(P, 's3gen_v3.pt'), weights_only=True), strict=False); g.to(dev).eval(); (AQ / 'moca').mkdir(exist_ok=True)
from transformers import WhisperProcessor, WhisperForConditionalGeneration
N = 'openai/whisper-small'; p = WhisperProcessor.from_pretrained(N); h = WhisperForConditionalGeneration.from_pretrained(N, torch_dtype=torch.float16).to('cuda').eval()
ouve = lambda w: p.batch_decode(h.generate(p(w, sampling_rate=16000, return_tensors='pt').input_features.to('cuda', torch.float16), language='pt', task='transcribe', max_new_tokens=60), skip_special_tokens=True)[0].strip()
d = g.embed_ref(librosa.load(AQ / 'saida/base.wav', sr=S3GEN_SR)[0], S3GEN_SR, device=dev)
with torch.inference_mode():
    for arq in ('f1', 'f2'):
        w = librosa.load(AQ / f'{arq}.wav', sr=16000)[0]
        for st, fo in ((0, 1.),):
            s = pm.Sound(np.float64(w), 16000); q = s.to_pitch().selected_array['frequency']; x = pm.praat.call(s, 'Change gender', 60, 450, fo, float(np.median(q[q > 0]) * 2 ** (st / 12)), 1.0, 1.0).values[0].astype(np.float32) if st else w
            tk, _ = g.tokenizer(torch.from_numpy(x).float().to(dev)[None])
            for k in range(8):
                torch.manual_seed(k); o, _ = g.inference(speech_tokens=tk, ref_dict=d); o = o.squeeze(0).float().cpu().numpy(); sf.write(AQ / f'moca/{arq}_{st}_{k}.wav', o, S3GEN_SR); print('F', f'{arq}_{st}_{k}', ouve(librosa.resample(o, orig_sr=S3GEN_SR, target_sr=16000)), flush=True)
print('PRONTO')
