"""Troca o timbre de falas atuadas pelo de uma amostra; ritmo e entonação ficam de quem atuou. Roda no PC do Felipe.
uso: python timbre.py pasta_com_wavs amostra.wav [tomadas, 8]. Sai em pasta/<fala>_<tomada>.wav, com a transcrição de cada uma para escolher a melhor"""
import os, sys
from confere import ouve
import librosa, torch, soundfile as sf
from pathlib import Path
from huggingface_hub import hf_hub_download as baixa
from chatterbox.models.s3gen import S3Gen, S3GEN_SR
ent, ref = Path(sys.argv[1]), sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
g = S3Gen(); g.load_state_dict(torch.load(baixa('ResembleAI/Chatterbox-Multilingual-pt-br', 's3gen_v3.pt'), weights_only=True), strict=False); g.to('cuda').eval()
d = g.embed_ref(librosa.load(ref, sr=S3GEN_SR)[0][:10 * S3GEN_SR], S3GEN_SR, device='cuda'); sai = ent / 'timbre'; sai.mkdir(exist_ok=True)
with torch.inference_mode():
    for f in sorted(ent.glob('*.wav')):
        tk, _ = g.tokenizer(torch.from_numpy(librosa.load(f, sr=16000)[0]).float().to('cuda')[None])
        for k in range(n): torch.manual_seed(k); o, _ = g.inference(speech_tokens=tk, ref_dict=d); o = o.squeeze(0).float().cpu().numpy(); sf.write(sai / f'{f.stem}_{k}.wav', o, S3GEN_SR); print('F', f'{f.stem}_{k}', ouve(librosa.resample(o, orig_sr=S3GEN_SR, target_sr=16000)), flush=True)
print('PRONTO')
