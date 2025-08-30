from gtts import gTTS
import io
import base64

def text_to_speech(text: str, lang: str = 'en'):
    """
    Converts a text string to speech and returns it as a base64 encoded string.
    This avoids saving files to disk, which is better for web applications.

    Args:
        text: The text to be converted to speech.
        lang: The language for the speech synthesis (e.g., 'en', 'hi', 'es').

    Returns:
        A base64 encoded string of the MP3 audio data, or None if an error occurs.
    """
    try:
        # Create a gTTS object
        tts = gTTS(text=text, lang=lang, slow=False)

        # Use an in-memory binary stream to hold the audio data
        mp3_fp = io.BytesIO()
        tts.write_to_fp(mp3_fp)
        
        # Reset the stream's position to the beginning
        mp3_fp.seek(0)
        
        # Read the binary data and encode it in base64
        base64_audio = base64.b64encode(mp3_fp.read()).decode('utf-8')
        
        return base64_audio

    except Exception as e:
        print(f"An error occurred during text-to-speech conversion: {e}")
        return None

