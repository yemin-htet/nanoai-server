from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import Response
from image_generator import generate_aged_image

app = FastAPI()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/api/generate-aged-image")
async def generate_aged_image_route(
    image: UploadFile = File(...),
    is_positive: bool = Form(...),
):
    # Validate file type
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {image.content_type}. Use JPEG, PNG, or WebP.",
        )
    # Read and validate size
    image_bytes = await image.read()
    if len(image_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10 MB).")

    # Call the AI model
    try:
        result = generate_aged_image(image_bytes, is_positive, mime_type=image.content_type)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return Response(content=result, media_type="image/png")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)