import base64
import mimetypes
from dotenv import load_dotenv
from google import genai

load_dotenv()  # must run before creating the client

client = genai.Client()

POSITIVE_PROMPT = '''Using the provided photo, age this person naturally to 65-70 years old
while keeping their facial identity, bone structure, and key features clearly
recognizable. Show them with a wide, confident, open-mouth smile that clearly
displays their teeth. Their teeth are healthy and well cared for after a
lifetime of good oral hygiene: a complete set of natural teeth, clean and
evenly aligned, natural ivory-white color, with healthy pink gums. Their
face shows normal, graceful aging with natural wrinkles and gray hair,
a full and well-supported lower face, and a warm, vibrant, healthy appearance.
Photorealistic portrait, soft natural lighting, neutral background.'''

NEGATIVE_PROMPT = '''Using the provided photo, age this person naturally to 65-70 years old while
keeping their facial identity, bone structure, and key features clearly recognizable. Show them
with a neutral, slightly sad and tired expression — not smiling — with lips gently parted just
enough that their teeth are still visible. Their teeth show the effects of decades of poor oral
hygiene: several missing teeth with visible gaps, remaining teeth yellowed and stained with
visible decay, crooked and worn down, with receding and inflamed gums. The tooth loss has
caused a slightly sunken mouth and shortened lower face, making them look older and more
tired. Downcast, weary eyes and a subdued overall demeanor. Natural wrinkles and gray hair
consistent with their age. Photorealistic portrait, soft natural lighting, neutral background.'''


def generate_aged_image(image_bytes: bytes, is_positive: bool, mime_type: str = "image/jpeg") -> bytes:
    """Generate an aged version of the person in the photo.
    Args:
        image_bytes: Raw bytes of the input photo.
        is_positive: True = healthy teeth version, False = neglected teeth version.
        mime_type: MIME type of the input image ("image/jpeg" or "image/png").
    Returns:
        Raw bytes of the generated PNG image.
    """
    prompt = POSITIVE_PROMPT if is_positive else NEGATIVE_PROMPT

    interaction = client.interactions.create(
        model="gemini-3.1-flash-image",
        input=[
            {"type": "text", "text": prompt},
            {
                "type": "image",
                "data": base64.b64encode(image_bytes).decode("utf-8"),
                "mime_type": mime_type,
            },
        ],
    )

    if interaction.output_image is None:
        raise RuntimeError("The model did not return an image.")

    return base64.b64decode(interaction.output_image.data)

# Example usage
if __name__ == "__main__":
    input_path = "images/messi.jpg"
    mime = mimetypes.guess_type(input_path)[0] or "image/jpeg"

    with open(input_path, "rb") as f:
        image_bytes = f.read()

    result = generate_aged_image(image_bytes, is_positive=False, mime_type=mime)

    with open("images/generated_messi2.png", "wb") as f:
        f.write(result)