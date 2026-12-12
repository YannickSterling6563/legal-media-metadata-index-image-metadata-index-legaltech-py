from datetime import date
from src.legal_media_index import MatterIntake, decide_index

def test_real_metadata_controls_index_and_preserves_signed_delivery():
    matter = MatterIntake("MAT-104", "exhibit.jpg", "img_1", 1200, 800, "jpg", "MAT-104/order.pdf", date(2026, 11, 5))
    result = decide_index(matter, {"width": 1600, "height": 1000, "format": "jpg"}, "https://signed.example/order.pdf")
    assert result.indexed is True
    assert result.delivery_url == "https://signed.example/order.pdf"

def test_filename_is_not_the_indexing_signal():
    matter = MatterIntake("MAT-105", "looks-right.jpg", "img_2", 1200, 800, "jpg", "MAT-105/order.pdf", date(2026, 11, 6))
    result = decide_index(matter, {"width": 640, "height": 480, "format": "png"}, "https://signed.example/order.pdf")
    assert result.indexed is False
    assert result.delivery_url is None
