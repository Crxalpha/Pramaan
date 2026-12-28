"""Read a Pramaan QR from a photo locally using OpenCV."""
from io import BytesIO
import re

from PIL import Image, ImageOps, UnidentifiedImageError

SERIAL_PATTERN = re.compile(r"PR-[0-9A-F]{6}", re.IGNORECASE)


class ScannerUnavailable(Exception):
    """The optional computer vision packages are missing."""


def decode_serial(image_bytes):
    """Return a valid Pramaan serial, or None if the photo cannot be read.

    Photos stay on the local Streamlit server. No online QR service is used.
    """
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise ScannerUnavailable("Install the packages in requirements.txt.") from exc

    try:
        with Image.open(BytesIO(image_bytes)) as original:
            # Limit large phone photos before sending them to the detector.
            original.thumbnail((2000, 2000))
            image = ImageOps.exif_transpose(original).convert("L")
            pixels = np.array(image)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return None

    detector = cv2.QRCodeDetector()
    # Try each quarter turn because some phone photos are sideways.
    for turns in range(4):
        rotated = np.ascontiguousarray(np.rot90(pixels, turns))
        try:
            text, _, _ = detector.detectAndDecode(rotated)
        except cv2.error:
            continue
        if SERIAL_PATTERN.fullmatch(text.strip()):
            return text.strip().upper()
    return None
