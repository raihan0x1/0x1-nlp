"""
Emoji normalizer for Indonesian text processing.
"""

import re

from ox1nlp.datasets.loaders import DatasetLoader

_EMOTICON_MAP: dict[str, str] = {
    ":-)": "😊",
    ":)": "😊",
    ":-D": "😄",
    ":D": "😄",
    ":-(": "😞",
    ":(": "😞",
    ":'-(": "😢",
    ":'(": "😢",
    ";-)": "😉",
    ";)": "😉",
    ":-P": "😛",
    ":P": "😛",
    ":-p": "😛",
    ":p": "😛",
    ":-O": "😮",
    ":O": "😮",
    ":-o": "😮",
    ":o": "😮",
    ":-/": "😕",
    ":/": "😕",
    ":-|": "😐",
    ":|": "😐",
    ":-*": "😘",
    ":*": "😘",
    ">:(": "😠",
    "</3": "💔",
    "<3": "❤️",
    "^_^": "😊",
    "T_T": "😭",
    ">_<": "😣",
    "-_-": "😑",
    "xD": "😆",
    "XD": "😆",
}

# Match explicit emoticons only at safe whitespace/punctuation boundaries so
# URLs (https://), times (10:30), list labels (B)), and words stay intact.
_EMOTICON_PATTERN = re.compile(
    r"(?<!\S)("
    + "|".join(re.escape(k) for k in sorted(_EMOTICON_MAP, key=len, reverse=True))
    + r")(?=$|\s|[.,!?])"
)
_SHORTCODE_PATTERN = re.compile(r"(?<!\w):([^:\s]+):(?!\w)")
_CANONICAL_NAME_PATTERN = re.compile(
    r"(?<![\w:-])([A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)+)(?![\w:-])"
)


class EmojiConverter:
    """Converter for emoji to Indonesian text and vice versa."""

    def __init__(self, language: str = "indonesian", **kwargs):
        """Initialize emoji converter.

        Args:
            language: Language code
            **kwargs: Additional arguments
        """
        self.language = language
        self.emoji_to_text: dict[str, str] = {}
        self.text_to_emoji: dict[str, str] = {}
        self.emoji_data: list[dict] = []

    def _load_data(self):
        """Load emoji data dari CSV."""
        try:
            loader = DatasetLoader()
            dataset = loader.load_emoji_dataset(language=self.language)

            self.emoji_data = dataset
            self.emoji_to_text = {}
            self.text_to_emoji = {}

            # Build emoji to text mapping and canonical reverse shortcodes.
            # Keep the first (base) emoji when duplicate names occur so skin-tone
            # variants do not overwrite base entries, and skip single-word prose aliases.
            for item in dataset:
                emoji = item.get("emoji", "")
                name_id = item.get("name_id", "")

                if emoji and name_id:
                    self.emoji_to_text.setdefault(emoji, name_id)
                    self.text_to_emoji.setdefault(name_id.lower(), emoji)

            for item in dataset:
                emoji = item.get("emoji", "")
                alias = item.get("alias", "")
                if emoji and alias:
                    self.text_to_emoji.setdefault(alias.lower(), emoji)

        except OSError:
            self.emoji_data = []
            self.emoji_to_text = {}
            self.text_to_emoji = {}

    def emoji_to_text_convert(self, text: str) -> str:
        """Convert emoji to Indonesian text."""
        if not text:
            return text

        result = text
        for emoji, indonesia_text in self.emoji_to_text.items():
            # Replace emoji with Indonesian text
            result = result.replace(emoji, f" {indonesia_text} ")

        # Clean up extra spaces
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def text_to_emoji_convert(self, text: str) -> str:
        """Convert explicit emoticons, :shortcodes:, and canonical underscore emoji names to emojis.

        Ordinary prose words are left intact.

        Args:
            text: Input text containing explicit emoticons, :shortcodes:, or canonical emoji names

        Returns:
            Text with recognized emoji tokens converted to emojis
        """
        if not text:
            return text

        # 1. Explicit :shortcode: tokens (supports both single-word and underscore names).
        if self.text_to_emoji:
            text = _SHORTCODE_PATTERN.sub(
                lambda m: self.text_to_emoji.get(m.group(1).lower(), m.group(0)),
                text,
            )

        # 2. Explicit ASCII emoticons at safe boundaries.
        text = _EMOTICON_PATTERN.sub(lambda m: _EMOTICON_MAP[m.group(1)], text)

        # 3. Bare canonical underscore-joined emoji names (for emoji_to_text round-trip).
        if self.text_to_emoji:

            def _replace_canonical(match: re.Match[str]) -> str:
                token = match.group(1)
                if "_" not in token:
                    return token
                return self.text_to_emoji.get(token.lower(), token)

            text = _CANONICAL_NAME_PATTERN.sub(_replace_canonical, text)

        return text
