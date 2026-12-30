"""
Spell corrector untuk Bahasa Indonesia menggunakan DatasetLoader.
"""

from ox1nlp.datasets.loaders import DatasetLoader

_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
# English words routinely end in these doubled letters (e.g. dress, small, staff, coffee).
_COMMON_DOUBLE_ENDINGS = frozenset("slefzod")
_LEADING_PUNCT = '([{"\''
_TRAILING_PUNCT = '.,!?;:)]}"\''


class SpellCorrector:
    """Spell correction untuk bahasa Indonesia menggunakan DatasetLoader."""

    def __init__(self):
        self.slang_dict = {}
        self.wordlist = set()
        self._load_data()

    def _load_data(self):
        """Load slang dictionary dan wordlist menggunakan DatasetLoader."""
        loader = DatasetLoader()
        slang_data = loader.load_slang_dataset()
        self.slang_dict = {item["slang"]: item["formal"] for item in slang_data}
        self.wordlist = set(loader.load_wordlist_dataset())

    def _find_safe_correction(self, word_lower: str) -> str | None:
        """Find a single high-confidence 1-edit Indonesian correction or None."""
        # 1. Unique adjacent transposition keeping the first letter intact
        # (same character multiset, e.g. 'sekloah' -> 'sekolah').
        transposes = {
            word_lower[:i] + word_lower[i + 1] + word_lower[i] + word_lower[i + 2 :]
            for i in range(1, len(word_lower) - 1)
            if word_lower[i] != word_lower[i + 1]
        } & self.wordlist
        if len(transposes) == 1:
            return next(iter(transposes))

        # 2. Collapse accidental repeated letters (triples, aa/ii/uu, or Indonesian-atypical
        # trailing doubles) without mangling English interior double consonants like 'setting'.
        dup_candidates = set()
        for i in range(len(word_lower) - 1):
            ch = word_lower[i]
            if ch != word_lower[i + 1]:
                continue
            is_triple = (i + 2 < len(word_lower) and word_lower[i + 2] == ch) or (
                i > 0 and word_lower[i - 1] == ch
            )
            is_trailing = (i + 2 == len(word_lower)) and ch not in _COMMON_DOUBLE_ENDINGS
            is_double_vowel = ch in {"a", "i", "u"}
            if is_triple or is_trailing or is_double_vowel:
                candidate = word_lower[:i] + word_lower[i + 1 :]
                if candidate in self.wordlist:
                    dup_candidates.add(candidate)
        if len(dup_candidates) == 1:
            return next(iter(dup_candidates))

        # 3. Unique interior single-character omission on longer words
        # (e.g. 'pemograman' -> 'pemrograman', 'apliksi' -> 'aplikasi').
        if len(word_lower) >= 6:
            inserts = {
                word_lower[:i] + c + word_lower[i:]
                for i in range(1, len(word_lower))
                for c in _ALPHABET
            } & self.wordlist
            if len(inserts) == 1:
                return next(iter(inserts))

        return None

    def correct_word(self, word: str) -> str:
        """Koreksi satu kata."""
        if not word or len(word) < 2:
            return word

        word_lower = word.lower()

        # 1. Cek di slang dictionary dulu (prioritas tertinggi)
        if word_lower in self.slang_dict:
            return self.slang_dict[word_lower]

        # 2. Cek apakah kata sudah benar di wordlist
        if word_lower in self.wordlist:
            return word

        # 3. Guard fuzzy correction so OOV words, English loanwords, proper nouns,
        # acronyms, short words, and alphanumeric tokens are preserved intact.
        if (
            self.wordlist
            and word.isascii()
            and word.isalpha()
            and word.islower()
            and len(word_lower) >= 5
        ):
            match = self._find_safe_correction(word_lower)
            if match is not None:
                return match

        # 4. Jika tidak ada koreksi berkeyakinan tinggi, kembalikan kata asli
        return word

    def correct_sentence(self, sentence: str) -> str:
        """Koreksi kalimat (kata per kata)."""
        if not sentence:
            return sentence

        words = sentence.split()
        corrected_words = []

        for word in words:
            leading = ""
            trailing = ""
            clean_word = word

            while clean_word and clean_word[0] in _LEADING_PUNCT:
                leading += clean_word[0]
                clean_word = clean_word[1:]

            while clean_word and clean_word[-1] in _TRAILING_PUNCT:
                trailing = clean_word[-1] + trailing
                clean_word = clean_word[:-1]

            if clean_word:
                corrected_word = self.correct_word(clean_word)
                corrected_words.append(leading + corrected_word + trailing)
            else:
                corrected_words.append(word)

        return " ".join(corrected_words)
