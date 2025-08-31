from gtts import gTTS
import io
import base64

def text_to_speech(text, lang='en'):
    """
    Converts a text string to speech and returns it as a Base64 encoded string.
    This method is server-friendly as it operates entirely in memory,
    avoiding the need to save temporary files to the disk.

    Args:
        text (str): The text to be converted to speech.
        lang (str): The language code for the speech (e.g., 'en', 'hi').

    Returns:
        str: A Base64 encoded string representing the MP3 audio data,
             or None if an error occurs.
    """
    if not text:
        return None
    
    try:
        # Create a gTTS object with the specified text and language
        tts = gTTS(text=text, lang=lang)
        
        # Use an in-memory binary stream (BytesIO) instead of a file
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0) # Rewind the stream to the beginning
        
        # Encode the binary audio data to Base64
        audio_base64 = base64.b64encode(fp.read()).decode('utf-8')
        
        return audio_base64
        
    except Exception as e:
        # Log the error for debugging purposes
        print(f"Error in text_to_speech: {e}")
        return None

