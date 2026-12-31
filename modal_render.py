"""Voice generation on a Modal GPU: balade.render sends the dialogue turns, gets one WAV back."""
import modal

import balade

TTS_MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"

app = modal.App("balade")
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("faster-qwen3-tts", "transformers==4.57.3", "soundfile", "numpy")  # qwen-tts breaks on 5.x
         .add_local_python_source("balade"))
voices = modal.Volume.from_name("balade-voices", create_if_missing=True)  # reference recordings stay off the public repo
models = modal.Volume.from_name("balade-models", create_if_missing=True)


@app.function(image=image, gpu=["L4", "A10", "T4"], timeout=3600,  # L4 alone can queue for long
              volumes={"/voices": voices, "/root/.cache/huggingface": models})
def speak(turns: list[tuple[str, str]]) -> bytes:
    """WAV of every (voice, text) turn in order, 0.25 s apart, with a retake when a take runs away or comes out empty."""
    import io

    import numpy as np
    import soundfile
    from faster_qwen3_tts import FasterQwen3TTS

    model = FasterQwen3TTS.from_pretrained(TTS_MODEL)
    models.commit()
    parts, rate = [], 24000
    for voice, text in turns:
        ref_text = open(f"/voices/{voice}.txt").read().strip()
        for piece in balade.chunks(text):
            expected = len(piece) / balade.CHARS_PER_SECOND
            for _ in range(balade.TAKES):
                audio, rate = model.generate_voice_clone(text=piece, language="French",
                                                         ref_audio=f"/voices/{voice}.wav", ref_text=ref_text)
                take = np.concatenate([np.asarray(a, dtype=np.float32).ravel() for a in audio])
                if 0.4 * expected < len(take) / rate < 2.5 * expected:
                    break
                print(f"retake: {len(take) / rate:.0f} s for {expected:.0f} s expected", flush=True)
            parts += [take, np.zeros(int(0.25 * rate), dtype=np.float32)]
    wav = io.BytesIO()
    soundfile.write(wav, np.concatenate(parts), rate, format="WAV")
    return wav.getvalue()


def synthesize(turns: list[tuple[str, str]]) -> bytes:
    """Upload the references of the voices used, then run `speak` remotely."""
    with voices.batch_upload(force=True) as batch:
        for voice in {voice for voice, _ in turns}:
            for ext in ("wav", "txt"):
                batch.put_file(balade.VOICES / f"{voice}.{ext}", f"/{voice}.{ext}")
    with modal.enable_output(), app.run():
        return speak.remote(turns)
