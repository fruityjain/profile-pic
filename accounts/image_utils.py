import io

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def process_avatar(uploaded_file):
    """Turn any uploaded image into a clean square JPEG.

    - applies the EXIF rotation (phone photos), then drops all EXIF data
      (this also removes GPS location -> privacy)
    - flattens transparency onto a white background (JPEG has no alpha)
    - centre-crops and resizes to AVATAR_DIMENSION x AVATAR_DIMENSION
    """
    size = settings.AVATAR_DIMENSION
    uploaded_file.seek(0)
    img = Image.open(uploaded_file)
    img = ImageOps.exif_transpose(img)

    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.getchannel("A"))
        img = background
    else:
        img = img.convert("RGB")

    img = ImageOps.fit(img, (size, size), Image.LANCZOS)

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=88, optimize=True)
    return ContentFile(buffer.getvalue())
