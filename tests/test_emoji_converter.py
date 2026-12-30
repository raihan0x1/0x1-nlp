"""EmojiConverter: explicit emoticons, shortcodes, and canonical names only."""

from ox1nlp.preprocessing.normalization.emoji import EmojiConverter


def _converter() -> EmojiConverter:
    conv = EmojiConverter()
    conv._load_data()
    return conv


def test_text_to_emoji_preserves_ordinary_prose_words():
    conv = _converter()
    prose_samples = [
        "Saya pergi ke pasar membeli kopi dan roti pagi ini",
        "Saya senang wajah tersenyum",
        "Hari ini hujan deras di Jakarta, saya makan siang di kantor.",
        "Anak itu marah karena kalah main bola di sekolah",
        "Target 2.000 lokasi pada 2027, naik 15 persen di 1111 desa",
        "Look at the star, monkey, cow, and bird in the sky",
    ]
    for text in prose_samples:
        assert conv.text_to_emoji_convert(text) == text


def test_text_to_emoji_converts_explicit_shortcodes():
    conv = _converter()
    assert conv.text_to_emoji_convert(":wajah_gembira:") == "😀"
    assert conv.text_to_emoji_convert(":WAJAH_GEMBIRA:") == "😀"
    assert (
        conv.text_to_emoji_convert("Hari ini cerah :matahari: dan semangat :api:!")
        == "Hari ini cerah ☀️ dan semangat 🔥!"
    )
    assert (
        conv.text_to_emoji_convert("Halo :bendera_indonesia: :hati_merah:")
        == "Halo 🇮🇩 ❤️"
    )
    assert conv.text_to_emoji_convert(":tidak_ada_emoji:") == ":tidak_ada_emoji:"


def test_text_to_emoji_converts_explicit_emoticons_with_safe_boundaries():
    conv = _converter()
    assert conv.text_to_emoji_convert("Saya senang hari ini :)") == "Saya senang hari ini 😊"
    assert conv.text_to_emoji_convert("Keren banget :D") == "Keren banget 😄"
    assert conv.text_to_emoji_convert("Sedih banget :(") == "Sedih banget 😞"
    assert conv.text_to_emoji_convert("Oke siap ;)") == "Oke siap 😉"
    assert conv.text_to_emoji_convert("I <3 Indonesia") == "I ❤️ Indonesia"
    assert conv.text_to_emoji_convert("Lucu banget xD") == "Lucu banget 😆"
    assert conv.text_to_emoji_convert("Halo :), apa kabar?") == "Halo 😊, apa kabar?"


def test_text_to_emoji_does_not_corrupt_urls_times_or_identifiers():
    conv = _converter()
    safe_samples = [
        "Kunjungi https://example.com jam 10:30 atau 12:30:00",
        "Pilihan A) satu B) dua",
        "nilai x<3 atau 0xDEADBEEF",
        "my_wajah_gembira_var dan foo-wajah_gembira-bar",
        "foo:)bar",
    ]
    for text in safe_samples:
        assert conv.text_to_emoji_convert(text) == text


def test_text_to_emoji_supports_canonical_underscore_names_and_roundtrip():
    conv = _converter()
    assert conv.text_to_emoji_convert("wajah_gembira") == "😀"
    assert conv.text_to_emoji_convert("bendera_indonesia") == "🇮🇩"
    as_text = conv.emoji_to_text_convert("Saya senang 😊")
    assert conv.text_to_emoji_convert(as_text) == "Saya senang 😊"
    assert conv.text_to_emoji_convert("") == ""
