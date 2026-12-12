import asyncio
import os
import tempfile
import edge_tts
import gradio as gr

FALLBACK_VOICES = [
    "hi-IN-SwaraNeural (Female)",
    "hi-IN-MadhurNeural (Male)",
    "en-IN-NeerjaNeural (Female)",
    "en-IN-PrabhatNeural (Male)",
    "en-US-JennyNeural (Female)",
    "en-US-GuyNeural (Male)",
]

async def get_voices():
    try:
        voices = await edge_tts.list_voices()
        filtered = [
            f"{v['ShortName']} ({v['Gender']})"
            for v in voices
            if v["Locale"].startswith(("hi-IN", "en-IN", "en-US"))
        ]
        return sorted(filtered) if filtered else FALLBACK_VOICES
    except Exception:
        return FALLBACK_VOICES

VOICE_LIST = asyncio.run(get_voices())

async def text_to_speech(text, voice_label, rate, volume):
    if not text or not text.strip() or not voice_label:
        return None

    voice_short_name = voice_label.split(" (")[0]
    rate_str = f"{int(rate):+d}%"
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
            choices=VOICE_LIST,
            value=VOICE_LIST[0] if VOICE_LIST else None,
            label="Voice Chunein (Male / Female)",
        ),
        gr.Slider(
            minimum=-50,
            maximum=50,
            step=5,
            value=-10,
            label="Speed / Rate (%) — Soft awaz ke liye -10 rakhein",
        ),
        gr.Slider(
            minimum=-50,
            maximum=50,
            step=5,
            value=0,
            label="Volume (%)",
        ),
    ],
    outputs=gr.Audio(label="Generated Audio", type="filepath"),
    title="AI Voice TTS App (Hindi & English)",
)

port = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=port)
demo.launch(server_name="0.0.0.0", server_port=port)
