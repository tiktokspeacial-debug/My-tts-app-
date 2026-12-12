import asyncio
import os
import tempfile
import torch
import edge_tts
import gradio as gr
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

# --- 1. Edge-TTS Preset Voices (Fast, Hindi + English) ---
async def get_voices():
    voices = await edge_tts.list_voices()
    filtered = [
        f"{v['ShortName']} ({v['Gender']})"
        for v in voices
        if v["Locale"].startswith(("hi-IN", "en-IN", "en-US"))
    ]
    return sorted(filtered)

VOICE_LIST = asyncio.run(get_voices())

async def preset_tts(text, voice_label, rate, volume):
    if not text or not text.strip():
        return None
    voice_short_name = voice_label.split(" (")
    rate_str = f"{int(rate):+d}%"
    volume_str = f"{int(volume):+d}%"

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice_short_name,
        rate=rate_str,
        volume=volume_str,
    )
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    await communicate.save(tmp.name)
    return tmp.name

# --- 2. Custom Voice Cloning (Hindi + English) ---
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CLONE_MODEL = None

def load_clone_model():
    global CLONE_MODEL
    if CLONE_MODEL is None:
        CLONE_MODEL = ChatterboxMultilingualTTS.from_pretrained(device=DEVICE)
    return CLONE_MODEL

def clone_voice_tts(text, lang_code, ref_audio):
    if not text or not text.strip():
        return None
    model = load_clone_model()
    kwargs = {"audio_prompt_path": ref_audio} if ref_audio else {}
    wav = model.generate(text[:300], language_id=lang_code, **kwargs)
    return (model.sr, wav.squeeze(0).numpy())

# --- 3. Gradio UI (2 Tabs) ---
with gr.Blocks(title="AI Voice Studio") as demo:
    gr.Markdown("## AI Voice Studio — Preset & Custom Voice")

    with gr.Tab("Preset Voices (Hindi & English)"):
        p_text = gr.Textbox(label="Text likhein", lines=4)
        p_voice = gr.Dropdown(
            choices=VOICE_LIST,
            value=VOICE_LIST if VOICE_LIST else None,
            label="Voice Chunein (Male / Female)",
        )
        p_rate = gr.Slider(-50, 50, step=5, value=-10, label="Speed / Rate (%)")
        p_vol = gr.Slider(-50, 50, step=5, value=0, label="Volume (%)")
        p_btn = gr.Button("Audio Banayein")
        p_out = gr.Audio(label="Generated Audio", type="filepath")
        p_btn.click(fn=preset_tts, inputs=[p_text, p_voice, p_rate, p_vol], outputs=p_out)

    with gr.Tab("Custom Voice (Record / Upload)"):
        c_text = gr.Textbox(label="Text likhein (Max 300 chars)", lines=4)
        c_lang = gr.Dropdown(
            choices=[("Hindi", "hi"), ("English", "en")],
            value="hi",
            label="Language Chunein",
        )
        c_ref = gr.Audio(
            sources=["microphone", "upload"],
            type="filepath",
            label="Awaz Record Karein ya File Upload Karein (10-30 sec saaf awaz)",
        )
        c_btn = gr.Button("Clone Voice & Generate")
        c_out = gr.Audio(label="Cloned Output Audio")
        c_btn.click(fn=clone_voice_tts, inputs=[c_text, c_lang, c_ref], outputs=c_out)

port = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=port)
