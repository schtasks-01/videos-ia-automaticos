"""Confere e prepara os clipes.
  python video.py conferir clip1.mp4 [clip2.mp4 ...]
  python video.py preparar entrada.mp4 saida.mp4 [--inicio 0.06]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def rodar(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True)
    except FileNotFoundError:
        sys.exit(f"Falta instalar o {cmd[0]} (vem no pacote do ffmpeg).")
    if r.returncode:
        sys.exit(f"Erro no {cmd[0]}: {r.stderr.decode(errors='replace')[-600:]}")
    return r.stdout


def info(arq):
    d = json.loads(rodar(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,width,height", "-of", "json", str(arq)]))
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        sys.exit(f"{arq}: não tem vídeo")
    return float(d["format"]["duration"]), v["width"], v["height"], any(s["codec_type"] == "audio" for s in d["streams"])


def conferir(arquivos):
    for arq in arquivos:
        if not arq.is_file():
            sys.exit(f"Não achei: {arq}")
    try:
        import numpy as np
        from faster_whisper import WhisperModel
        modelo = WhisperModel("medium", device="cpu", compute_type="int8")
    except ImportError:
        modelo = None
        print("AVISO: sem faster-whisper, a fala não foi conferida (pip install faster-whisper)")
    for arq in arquivos:
        dur, larg, alt, som = info(arq)
        print(f"== {arq.name}: {dur:.2f} s, {larg}x{alt}")
        folha = arq.with_name(arq.stem + "_quadros.jpg")
        filtro = ("[0:v]split[a][b];"
                  "[a]trim=end_frame=3,scale=400:-2,tile=3x1,scale=1200:-2[topo];"
                  f"[b]fps=12/{dur:.3f},scale=200:-2,tile=6x2,scale=1200:-2[resto];"
                  "[topo][resto]vstack")
        rodar(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-filter_complex", filtro,
               "-frames:v", "1", "-update", "1", str(folha)])
        print(f"   quadros: {folha}")
        if not som:
            print("   SEM SOM")
        elif modelo:
            bruto = rodar(["ffmpeg", "-v", "error", "-i", str(arq), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
            audio = np.frombuffer(bruto, dtype=np.int16).astype(np.float32) / 32768
            trechos, _ = modelo.transcribe(audio, language="pt")
            for s in trechos:
                print(f"   {s.start:.1f}-{s.end:.1f}  {s.text.strip()}")


def preparar(entrada, saida, inicio):
    if not entrada.is_file():
        sys.exit(f"Não achei: {entrada}")
    if entrada.resolve() == saida.resolve():
        sys.exit("A saída precisa ter outro nome.")
    saida.parent.mkdir(parents=True, exist_ok=True)
    rodar(["ffmpeg", "-v", "error", "-y", "-ss", str(inicio), "-i", str(entrada),
           "-vf", "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1",
           "-c:v", "libx264", "-crf", "18", "-maxrate", "8500k", "-bufsize", "12000k", "-preset", "slow",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)])
    dur, larg, alt, _ = info(saida)
    mb = saida.stat().st_size / 1e6
    print(f"{saida}: {dur:.2f} s, {larg}x{alt}, {mb:.1f} MB" + ("  ACIMA DE 10 MB" if mb > 10 else ""))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="acao", required=True)
c = sub.add_parser("conferir")
c.add_argument("arquivos", nargs="+", type=Path)
r = sub.add_parser("preparar")
r.add_argument("entrada", type=Path)
r.add_argument("saida", type=Path)
r.add_argument("--inicio", type=float, default=0.0)
a = p.parse_args()
if a.acao == "conferir":
    conferir(a.arquivos)
else:
    preparar(a.entrada, a.saida, a.inicio)
