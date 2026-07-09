# NanoAI Server

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.139-009688?logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-Nano%20Banana%202-8E75B2?logo=googlegemini&logoColor=white)
![Unity](https://img.shields.io/badge/Client-Unity-000000?logo=unity&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

A FastAPI backend that uses Google's Gemini image model (Nano Banana 2, `gemini-3.1-flash-image`) to generate an aged portrait (65–70 years old) from a user's photo, showing the long-term impact of oral health habits.

Given a photo of a person, the server produces one of two versions:

- **Positive** — the person aged naturally with a confident smile and healthy, well-cared-for teeth after a lifetime of good oral hygiene.
- **Negative** — the person aged with the visible effects of decades of poor oral hygiene: missing and decayed teeth, receding gums, and a sunken lower face.

The two images are intended to be shown side by side (e.g. in a Unity client) to help users visualize why oral health matters.

## Architecture

```
Unity client (or any HTTP client)
        │  multipart/form-data (photo + is_positive)
        ▼
FastAPI server (this repo)  ──────►  Gemini API (gemini-3.1-flash-image)
        │                                 │
        ◄──────── generated PNG ──────────┘
```

The Gemini API key lives only on this server. Clients never see or hold the key.

## Project Structure

```
nanoai-server/
├── main.py               # FastAPI app and the /api/generate-aged-image route
├── image_generator.py    # Gemini client, prompts, and generate_aged_image()
├── requirements.txt      # Python dependencies
├── .env                  # GEMINI_API_KEY (not committed — see .gitignore)
└── images/               # Local test images (not committed)
```

## Requirements

- Python 3.13 (3.10+ should work)
- A Google AI Studio API key with billing enabled (Tier 1 or higher — the free tier has no image-generation quota and returns 429 errors)

## Setup

1. **Clone and create a virtual environment**

   ```powershell
   git clone https://github.com/yemin-htet/nanoai-server.git
   cd nanoai-server
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install dependencies**

   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure the API key**

   Create a `.env` file in the project root:

   ```
   GEMINI_API_KEY=your_key_here
   ```

   Get a key from [Google AI Studio](https://aistudio.google.com/). Never commit this file.

## Running the Server

Local development (this machine only):

```powershell
uvicorn main:app --reload
```

Or simply run `python main.py` (the `__main__` block starts uvicorn).

To accept requests from other devices on the same network (e.g. a Unity app on a phone):

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

Then use this machine's LAN IP (find it with `ipconfig`) in the client, and allow port 8000 through Windows Firewall.

Interactive API docs are available at `http://127.0.0.1:8000/docs` — you can upload a test image and call the endpoint directly from the browser.

## API Reference

### `POST /api/generate-aged-image`

Generates the aged portrait.

**Request** — `multipart/form-data`:

| Field         | Type    | Required | Description                                          |
|---------------|---------|----------|------------------------------------------------------|
| `image`       | file    | yes      | Photo of a person. JPEG, PNG, or WebP. Max 10 MB.    |
| `is_positive` | boolean | yes      | `true` = healthy-teeth version, `false` = neglected. |

**Response**

- `200` — raw PNG bytes of the generated image (`Content-Type: image/png`)
- `400` — unsupported file type, empty file, or file too large
- `422` — missing required field
- `502` — the model did not return an image (e.g. blocked by safety filters)

**Example (Python)**

```python
import requests

with open("photo.jpg", "rb") as f:
    response = requests.post(
        "http://127.0.0.1:8000/api/generate-aged-image",
        files={"image": ("photo.jpg", f, "image/jpeg")},
        data={"is_positive": "true"},
        timeout=120,
    )

with open("result.png", "wb") as f:
    f.write(response.content)
```

**Example (curl)**

```bash
curl -X POST "http://127.0.0.1:8000/api/generate-aged-image" \
  -F "image=@photo.jpg;type=image/jpeg" \
  -F "is_positive=false" \
  --output result.png
```

**Example (Unity C#)**

```csharp
WWWForm form = new WWWForm();
form.AddBinaryData("image", photoBytes, "photo.jpg", "image/jpeg");
form.AddField("is_positive", "true");

using UnityWebRequest req = UnityWebRequest.Post("http://SERVER_IP:8000/api/generate-aged-image", form);
req.timeout = 120;
yield return req.SendWebRequest();

if (req.result == UnityWebRequest.Result.Success)
{
    Texture2D tex = new Texture2D(2, 2);
    tex.LoadImage(req.downloadHandler.data);
}
```

## Notes

- **Generation time**: a request typically takes several seconds end to end. Set client timeouts generously (60–120 s) and show a loading state in the UI.
- **Quota**: Gemini rate limits are applied per Google Cloud project. If you receive `429` errors, check your tier and quota in AI Studio.
- **Prompts** are defined server-side in `image_generator.py` (`POSITIVE_PROMPT` / `NEGATIVE_PROMPT`). Clients only send a boolean, so the API cannot be repurposed for arbitrary image generation.
- **Privacy**: user photos are processed in memory and are not stored by this server. Do not commit test photos in `images/` to the repository.

## Roadmap

- [ ] API key / auth header for client requests
- [ ] Rate limiting per client
- [ ] Deployment beyond LAN (Cloud Run / ngrok for demos)
