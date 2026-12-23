
import os
from PIL import Image, ImageOps

UPLOAD_FOLDER = "static/uploads"
THUMBNAIL_FOLDER = "static/thumbnails"

os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)

count = 0

for filename in os.listdir(UPLOAD_FOLDER):
    source_path = os.path.join(UPLOAD_FOLDER, filename)

    if not filename.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        continue

    try:
        with Image.open(source_path) as image:
            image = ImageOps.exif_transpose(image)
            image.thumbnail((700, 700))

            output_path = os.path.join(
                THUMBNAIL_FOLDER,
                os.path.splitext(filename)[0] + ".webp"
            )

            image.save(
                output_path,
                "WEBP",
                quality=78,
                method=6
            )

            count += 1

    except Exception as error:
        print(f"Could not process {filename}: {error}")

print(f"Successfully created {count} thumbnails!")
