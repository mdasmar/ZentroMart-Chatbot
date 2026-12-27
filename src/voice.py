from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import load_dotenv
from gnani.stt import GnaniSTTClient
from gnani.tts import GnaniTTSClient

load_dotenv()


def STT(audio_path):
    result = GnaniSTTClient().transcribe(str(audio_path), language_code="en-IN")
    return result["transcript"].strip()


def transcribe_recording(recording):
    with TemporaryDirectory() as folder:
        path = Path(folder) / "question.wav"
        path.write_bytes(recording.getvalue())
        return STT(path)


def TTS(answer):
    with TemporaryDirectory() as folder:
        path = Path(folder) / "reply.wav"
        GnaniTTSClient().synthesize(
            answer, voice="Kaveri", model="timbre-v2.5", language="en-IN",
            output_file=str(path),
        )
        return path.read_bytes()
