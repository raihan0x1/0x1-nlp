"""TextCleaner instance methods must stay callable after __init__."""

from ox1nlp.preprocessing.cleaning.text_cleaner import TextCleaner
from ox1nlp.preprocessing.cleaning.text_cleaner_word import TextCleanerWord
from ox1nlp.preprocessing.cleaning.text_replace import TextReplace


def test_remove_urls_is_callable_on_instance():
    cleaner = TextCleaner()
    result = cleaner.remove_urls("visit https://example.com please")
    assert "https://" not in result
    assert "visit" in result
    assert "please" in result


def test_remove_mentions_is_callable_on_instance():
    cleaner = TextCleaner()
    result = cleaner.remove_mentions("hello @user and friends")
    assert "@user" not in result
    assert "hello" in result
    assert "friends" in result


def test_get_options_returns_booleans_not_methods():
    options = TextCleaner().get_options()
    assert options["remove_urls"] is True
    assert options["remove_emoji"] is False
    assert all(isinstance(v, bool) for v in options.values())


def test_clean_html_is_callable_on_word_cleaner():
    cleaner = TextCleanerWord()
    result = cleaner.clean_html("<p>Hello <b>World</b></p>")
    assert "<" not in result
    assert "Hello" in result
    assert "World" in result


def test_replace_email_is_callable_on_instance():
    replacer = TextReplace()
    result = replacer.replace_email("mail me at john.doe@gmail.com thanks")
    assert result == "mail me at <email> thanks"


def test_remove_repeated_chars_keeps_numbers():
    cleaner = TextCleaner()
    assert cleaner.remove_repeated_chars("target 2.000 lokasi") == "target 2.000 lokasi"
    assert cleaner.remove_repeated_chars("Rp1.500.000, 1111") == "Rp1.500.000, 1111"
    assert cleaner.remove_repeated_chars("bangetttt!!!!") == "bangett!!"


# --- Bug 1: remove_phones ---


def test_remove_phones_strips_indonesian_and_international_numbers():
    cleaner = TextCleaner(remove_phones=True)
    cases = [
        ("Hubungi 0812-3456-7890 sekarang", "Hubungi sekarang"),
        ("Hubungi 0812-3456-78 sekarang", "Hubungi sekarang"),
        ("WA 0812 3456 7890 atau 081234567890", "WA atau"),
        ("Nomor +62-812-3456-7890 dan +62 812 3456 7890", "Nomor dan"),
        ("Kontak +6281234567890 atau 6281234567890", "Kontak atau"),
        ("Kantor (021) 123-4567 dan 021-555-1234", "Kantor dan"),
        ("Jogja 0274-555123 dan +62 (21) 555-1234", "Jogja dan"),
        ("US +1-800-555-0199 or +1 (555) 123-4567", "US or"),
        ("Office (555) 123-4567 and UK +44 20 7946 0958", "Office and UK"),
        ("SG +65 9123 4567 and JP +81-3-1234-5678", "SG and JP"),
    ]
    for raw, expected in cases:
        assert cleaner.remove_phones(raw, keep_numbers=False) == expected, raw


def test_remove_phones_preserves_dates_and_non_phone_ids():
    cleaner = TextCleaner(remove_phones=True)
    preserved_samples = [
        "Tanggal 2026-12-30 sampai 2027-01-15",
        "Jadwal 30/12/2026 dan 12-30-2026 serta 12-12-2026",
        "Rapat 08-12-2026 atau 02-12-2026 dan 08/12/2026",
        "Waktu 2026-12-30 14:30:00 WIB",
        "Pesanan INV-2026-123456 dan ORD-08123456789",
        "Referensi TRX-987654321 Order #123456789",
        "ID 1234567890 dan kode 987654321",
        "NIK 3201234567890001 dan akun 00123456789",
        "Server 192.168.1.100 port 8080",
        "Tahun 2025 2026 2027 angka 100 200 300",
    ]
    for sample in preserved_samples:
        assert cleaner.remove_phones(sample, keep_numbers=False) == sample
        assert cleaner.remove_phones(sample, keep_numbers=True) == sample


def test_remove_phones_mixed_sentence_and_keep_numbers_mode():
    cleaner = TextCleaner(remove_phones=True)
    text = (
        "Pesanan INV-2026-123456 tanggal 2026-12-30 hubungi "
        "+62-812-3456-7890 atau (021) 123-4567"
    )
    removed = cleaner.remove_phones(text, keep_numbers=False)
    assert removed == "Pesanan INV-2026-123456 tanggal 2026-12-30 hubungi atau"

    kept = cleaner.remove_phones(text, keep_numbers=True)
    assert kept == (
        "Pesanan INV-2026-123456 tanggal 2026-12-30 hubungi "
        "+6281234567890 atau 0211234567"
    )


# --- Bug 4: remove_emoji ---


def test_remove_emoji_strips_flags_zwj_vs16_and_newer_symbols():
    cleaner = TextCleaner(remove_emoji=True)
    cases = [
        ("Bendera 🇮🇩 Indonesia dan 🇺🇸 Amerika", "Bendera Indonesia dan Amerika"),
        ("Flag 🏴󠁧󠁢󠁥󠁮󠁧󠁿 England 🏴󠁧󠁢󠁳󠁣󠁴󠁿 Scotland", "Flag England Scotland"),
        ("Keluarga 👨‍👩‍👧‍👦 dan dokter 👩🏽‍⚕️ hebat", "Keluarga dan dokter hebat"),
        ("Semangat ❤️‍🔥 dan tenang 😶‍🌫️ pelangi 🏳️‍🌈", "Semangat dan tenang pelangi"),
        ("Cerah ☀️ cinta ❤️ bintang ⭐ lingkaran ⭕", "Cerah cinta bintang lingkaran"),
        ("Baru 🩷🩵🪿🫎🪼🛜 burung 🐦‍🔥 geleng 🙂‍↔️ rantai ⛓️‍💥", "Baru burung geleng rantai"),
        ("Keycap 1️⃣ #️⃣ *️⃣ jam ⏰⏳ merek ©️®️™️", "Keycap jam merek"),
        ("Halo😊dunia 🇮🇩Indonesia🇺🇸", "Halo dunia Indonesia"),
    ]
    for raw, expected in cases:
        result = cleaner.remove_emoji(raw)
        assert result == expected, raw
        assert "\uFE0F" not in result
        assert "\u200D" not in result


def test_remove_emoji_preserves_normal_text_and_punctuation():
    cleaner = TextCleaner(remove_emoji=True)
    samples = [
        "Halo, apa kabar?! (Baik-baik saja...)",
        "Harga Rp1.500.000, $20, €50, £30, ¥500, ₹100.",
        "© 2026 PT Contoh® Produk™ #1 *penting* 0-9",
        "Café résumé naïve — “kutipan” dan ‘petik’",
    ]
    for sample in samples:
        assert cleaner.remove_emoji(sample) == sample


def test_remove_emoji_cleans_all_bundled_emoji_dataset_entries():
    from ox1nlp.datasets.loaders import DatasetLoader

    cleaner = TextCleaner(remove_emoji=True)
    entries = DatasetLoader().load_emoji_dataset()
    leftovers = [
        (entry["emoji"], cleaner.remove_emoji(entry["emoji"]))
        for entry in entries
        if cleaner.remove_emoji(entry["emoji"]) != ""
    ]
    assert leftovers == []


# --- Bug 5: clean_html / remove_html ---


def test_clean_html_and_remove_html_strip_script_and_style_blocks():
    word_cleaner = TextCleanerWord()
    text_cleaner = TextCleaner()

    cases = [
        ("<script>alert('x')</script>Halo", "Halo"),
        ("<p>Hello <b>World</b>! <script>alert('test')</script></p>", "Hello World !"),
        (
            '<SCRIPT type="text/javascript">\nconst x = 1 < 2 && 3 > 1;\nalert("xss");\n</SCRIPT ><p>Aman</p>',
            "Aman",
        ),
        (
            "<style>body { color: red; } p > span { display: none; }</style><p>Halo dunia</p>",
            "Halo dunia",
        ),
        (
            "<style>.a{}</style><p>Satu</p><script>a()</script><p>Dua</p><script>b()</script>",
            "Satu Dua",
        ),
        ('<script src="app.js" />Halo dunia', "Halo dunia"),
        ("<p>Halo</p><script>alert(1)", "Halo"),
        ("<!-- hidden > comment --><p>Terlihat</p>", "Terlihat"),
        ("<scripts>Keep me</scripts> <styled>Too</styled>", "Keep me Too"),
        ("1 < 2 dan biasa saja", "1 < 2 dan biasa saja"),
        ("Plain text with 3 < 5 and 7 > 2", "Plain text with 3 < 5 and 7 > 2"),
    ]
    for raw, expected in cases:
        assert word_cleaner.clean_html(raw) == expected, f"clean_html: {raw}"
        assert text_cleaner.remove_html(raw) == expected, f"remove_html: {raw}"
