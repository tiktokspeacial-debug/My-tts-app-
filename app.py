import asyncio
import os
import tempfile
import edge_tts
import gradio as gr

BUNTY_PRESET = "Bunty - Friendly & Fun (Free Hindi Male)"

FALLBACK_VOICES = [
    "hi-IN-MadhurNeural (Male)",
    "hi-IN-SwaraNeural (Female)",
    "en-IN-PrabhatNeural (Male)",
    "en-IN-NeerjaNeural (Female)",
    "en-US-GuyNeural (Male)",
    "en-US-JennyNeural (Female)",
]

async def load_voices():
    try:
        voices = await edge_tts.list_voices()
        filtered = [
            f"{v['ShortName']} ({v['Gender']})"
            for v in voices
            if v["Locale"].startswith(("hi-IN", "en-IN", "en-US"))
        ]
        hindi_males = [
            v["ShortName"]
            for v in voices
            if v["Locale"].startswith("hi-IN") and v["Gender"] == "Male"
        ]
        default_male = hindi_males[0] if hindi_males else "hi-IN-MadhurNeural"
        return (sorted(filtered) if filtered else FALLBACK_VOICES), default_male
    except Exception:
        return FALLBACK_VOICES, "hi-IN-MadhurNeural"

VOICE_LIST, DEFAULT_HI_MALE = asyncio.run(load_voices())
DROPDOWN_CHOICES = [BUNTY_PRESET] + VOICE_LIST

async def text_to_speech(text, voice_label, rate, volume):
    if not text or not text.strip() or not voice_label:
        return None

    if voice_label == BUNTY_PRESET:
        voice_short_name = DEFAULT_HI_MALE
        effective_rate = int(rate) if rate != 0 else 10
    else:
        voice_short_name = voice_label.split(" (")[0]
        effective_rate = int(rate)

    rate_str = f"{effective_rate:+d}%"
    volume_str = f"{int(volume):+d}%"

    communicate = edge_tts.Communicate(
        text=text.strip(),
        voice=voice_short_name,
        rate=rate_str,
        volume=volume_str,
    )
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    await communicate.save(tmp.name)
    return tmp.name

demo = gr.Interface(
    fn=text_to_speech,
    inputs=[
        gr.Textbox(
            label="Text likhein (Hindi ya English)",
            lines=4,
            placeholder="Yahan apna Hindi ya English text likhein...",
        ),
        gr.Dropdown(
            choices=DROPDOWN_CHOICES,
            value=BUNTY_PRESET,
            label="Voice Chunein (Male / Female)",
        ),
        gr.Slider(-50, 50, step=5, value=0, label="Speed / Rate (%)"),
        gr.Slider(-50, 50, step=5, value=0, label="Volume (%)"),
    ],
    outputs=gr.Audio(label="Generated Audio", type="filepath"),
    title="Free AI Voice TTS App (Hindi & English)",
)

port = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=port)
