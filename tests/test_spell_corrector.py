"""Spell correction: slang first, then exact wordlist membership."""

from ox1nlp.preprocessing.normalization.spell_corrector import SpellCorrector


def test_correct_word_expands_slang():
    spell = SpellCorrector()
    assert spell.correct_word("yg") == "yang"
    assert spell.correct_word("gk") == "tidak"
    assert spell.correct_word("tdk") == "tidak"


def test_correct_word_keeps_known_wordlist_entry():
    spell = SpellCorrector()
    assert spell.correct_word("gadisnya") == "gadisnya"


def test_correct_sentence_preserves_trailing_punctuation():
    spell = SpellCorrector()
    assert spell.correct_sentence("yg gk?") == "yang tidak?"


def test_correct_word_preserves_oov_and_english_loanwords():
    spell = SpellCorrector()
    preserved = [
        "website",
        "online",
        "smartphone",
        "github",
        "instagram",
        "whatsapp",
        "tiktok",
        "android",
        "chatgpt",
        "kubernetes",
        "startup",
        "coding",
        "wifi",
        "covid",
        "setting",
        "support",
        "button",
        "linux",
        "ubuntu",
        "docker",
        "podcast",
        "streaming",
        "Raihan",
        "Darmawan",
        "Tokopedia",
        "Shopee",
        "Samsung",
        "NLP",
        "SDK",
        "CLI",
        "JSON",
        "2026",
        "v2",
        "covid19",
        "<email>",
        "xyzqwerty",
    ]
    for word in preserved:
        assert spell.correct_word(word) == word, word


def test_correct_word_fixes_high_confidence_indonesian_typos():
    spell = SpellCorrector()
    cases = {
        "sekloah": "sekolah",
        "indoneisa": "indonesia",
        "penelitain": "penelitian",
        "rumha": "rumah",
        "pekerjaaan": "pekerjaan",
        "tidaak": "tidak",
        "jakaarta": "jakarta",
        "makanann": "makanan",
        "pemograman": "pemrograman",
        "apliksi": "aplikasi",
        "mahsiswa": "mahasiswa",
        "komputr": "komputer",
        "informsi": "informasi",
        "teknolgi": "teknologi",
    }
    for typo, expected in cases.items():
        assert spell.correct_word(typo) == expected, typo


def test_correct_sentence_mixed_indonesian_and_english_loanwords():
    spell = SpellCorrector()
    raw = "gw udh buat website baru di github untuk belajar pemograman online."
    expected = "gue sudah buat website baru di github untuk belajar pemrograman online."
    assert spell.correct_sentence(raw) == expected
    assert spell.correct_sentence("(yg) 'website'!") == "(yang) 'website'!"
