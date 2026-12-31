"""Trial: render the opening of an episode on a Modal GPU, to compare speed and voices with the Mac render.

Run from the repo root: uvx modal run modal_render.py --script episodes/2026-12-31-opti.md
"""
import subprocess
import time
from pathlib import Path

import modal

import balade

TTS_MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
TRIAL_CHARS = 1800  # about two minutes of speech

app = modal.App("balade")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("faster-qwen3-tts", "transformers==4.57.3", "soundfile", "numpy")
         .add_local_python_source("balade"))
voices = modal.Volume.from_name("balade-voices", create_if_missing=True)  # reference recordings stay off the public repo
models = modal.Volume.from_name("balade-models", create_if_missing=True)


@app.function(image=image, gpu=["L4", "A10", "T4"], timeout=1800,
              volumes={"/voices": voices, "/root/.cache/huggingface": models})
def render(turns: list[tuple[str, str]]) -> dict:
    import io

    import numpy as np
    import soundfile
    from faster_qwen3_tts import FasterQwen3TTS

    started = time.time()
    model = FasterQwen3TTS.from_pretrained(TTS_MODEL)
    loaded = time.time()
    parts, rate = [], 24000
    for speaker, text in turns:
        name = speaker.lower()
        ref_text = Path(f"/voices/{name}.txt").read_text().strip()
        for piece in balade.chunks(text):
            audio, rate = model.generate_voice_clone(text=piece, language="French",
                                                     ref_audio=f"/voices/{name}.wav", ref_text=ref_text)
            parts += [np.concatenate([np.asarray(a, dtype=np.float32).ravel() for a in audio]),
                      np.zeros(int(0.25 * rate), dtype=np.float32)]
    audio = np.concatenate(parts)
    done = time.time()
    models.commit()
    wav = io.BytesIO()
    soundfile.write(wav, audio, rate, format="WAV")
    return {"wav": wav.getvalue(), "load_s": loaded - started, "generate_s": done - loaded,
            "audio_s": len(audio) / rate}


@app.local_entrypoint()
def main(script: str = "episodes/2026-12-31-opti.md", out: str = "build/modal-trial.mp3"):
    with voices.batch_upload(force=True) as batch:
        for speaker in balade.SPEAKERS:
            for ext in ("wav", "txt"):
                batch.put_file(balade.VOICES / f"{speaker.lower()}.{ext}", f"/{speaker.lower()}.{ext}")
    _, _, turns = balade.parse(Path(script).read_text())
    trial, total = [], 0
    for turn in turns:
        trial.append(turn)
        total += len(turn[1])
        if total >= TRIAL_CHARS:
            break
    result = render.remote(trial)
    wav = Path(out).with_suffix(".wav")
    wav.parent.mkdir(exist_ok=True)
    wav.write_bytes(result["wav"])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1", "-b:a", "64k", out], check=True)
    wav.unlink()
    print(f"model load {result['load_s']:.0f} s, generation {result['generate_s']:.0f} s for "
          f"{result['audio_s']:.0f} s of audio (real-time factor {result['audio_s'] / result['generate_s']:.2f}), {out}")
