"""Lista os trechos de fala de uma gravação corrida (início, fim, pico). uso: python corta.py gravacao [pausa em s, 0.9]"""
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
p = float(sys.argv[2]) if len(sys.argv) > 2 else .9
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '48000', '-c:a', 'pcm_f32le', '/tmp/rol.wav'], check=True); w, sr = sf.read('/tmp/rol.wav')
b = sosfiltfilt(butter(4, [120, 6000], 'band', fs=sr, output='sos'), w); db = np.array([10 * np.log10((b[i:i + 960] ** 2).mean() + 1e-12) for i in range(0, len(b) - 960, 480)]); on = db > max(-52, np.percentile(db, 97) - 40); i = k = 0
while i < len(on):
    if not on[i]: i += 1; continue
    j = i; g = 0
    while j < len(on) and g < p * 100: g = 0 if on[j] else g + 1; j += 1
    a, e = i * .01, (j - g) * .01; i = j
    if e - a > .2: k += 1; x = abs(w[int(a * sr):int(e * sr)]); print(f'{k:2d}  {a:6.2f} a {e:6.2f}  ({e - a:.1f} s)', 'ESTOUROU' if (x > .98).sum() > 300 else '')
