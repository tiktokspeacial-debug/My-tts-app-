import asyncio
import os
import tempfile
import edge_tts
import gradio as gr

async def get_indian_voices():
    voices = await edge_tts.list_voices()
    indian_voices = [
        v for v in voices
        if v.get("Locale", "").startswith(("hi-", "en-IN"))
    ]
    males = [v for v in indian_voices if v.get("Gender") == "Male"]
    females = [v for v in indian_voices if v.get("Gender") == "Female"]

    if len(males) < 4:
        extra_males = [v for v in voices if v.get("Gender") == "Male" and v not in males]
        males.extend(extra_males)
    if len(females) < 4:
        extra_females = [v for v in voices if v.get("Gender") == "Female" and v not in females]
        females.extend(extra_females)

    return males[:4], females[:4]

MALE_VOICES, FEMALE_VOICES = asyncio.run(get_indian_voices())

VOICE_CHOICES = (
    [f"Male ({v['Locale']}) - {v['ShortName']}" for v in MALE_VOICES]
    + [f"Female ({v['Locale']}) - {v['ShortName']}" for v in FEMALE_VOICES]
)

async def text_to_speech(text, selected_voice, rate, volume):
    if not text or not text.strip():
        raise gr.Error("Kripya bolne ke liye kuch text likhein (jaise: hi kese ho).")
    if not selected_voice:
        raise gr.Error("Kripya koi voice select karein.")

    voice_short_name = selected_voice.split(" - ", 1)[1]
    rate_str = f"{rate:+d}%"
    volume_str = f"{volume:+d}%"
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice_short_name,
        rate=rate_str,
        volume=volume_str,
    )
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    await communicate.save(tmp.name)
    return tmp.name

with gr.Blocks(title="Free Hindi & Multi-Voice TTS App") as demo:
    gr.Markdown("# 🎙️ Free Hindi/Hinglish & Multi-Voice TTS App")
    text_input = gr.Textbox(
        label="Apna Text Likhein",
        value="hi kese ho",
        lines=4,
    )
    with gr.Row():
        voice_dropdown = gr.Dropdown(
            choices=VOICE_CHOICES,
            value=VOICE_CHOICES[0] if VOICE_CHOICES else None,
            label="4 Male & 4 Female Voices (Hindi / Indian English)",
        )
        rate_slider = gr.Slider(-50, 50, value=0, step=5, label="Speed / Rate (%)")
        volume_slider = gr.Slider(-50, 50, value=0, step=5, label="Volume (%)")

    generate_btn = gr.Button("🔊 Speech Banayein", variant="primary")
    audio_output = gr.Audio(label="Generated Speech", type="filepath", autoplay=True)

    generate_btn.click(
        fn=text_to_speech,
        inputs=[text_input, voice_dropdown, rate_slider, volume_slider],
        outputs=audio_output,
    )

port = int(os.environ.get("PORT", 7860))
demo.launch(server_name="0.0.0.0", server_port=port)
