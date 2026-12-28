"""Scanner tests run offline. The real decoder test needs OpenCV installed."""
from io import BytesIO
from types import SimpleNamespace
import sys

import pytest
from PIL import Image

from qr_scanner import ScannerUnavailable, decode_serial
from qr_utils import qr_image


def test_decoder_accepts_only_pramaan_serial(monkeypatch):
    class Detector:
        def detectAndDecode(self, pixels):
            return "pr-ab12cd", None, None

    monkeypatch.setitem(sys.modules, "cv2", SimpleNamespace(QRCodeDetector=Detector, error=RuntimeError))
    assert decode_serial(qr_image("PR-AB12CD")) == "PR-AB12CD"
    assert decode_serial(b"not an image") is None


def test_missing_decoder(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2", None)
    with pytest.raises(ScannerUnavailable):
        decode_serial(b"")


def test_real_qr_round_trip():
    pytest.importorskip("cv2", reason="Install requirements.txt to test OpenCV decoding")
    assert decode_serial(qr_image("PR-AB12CD")) == "PR-AB12CD"
