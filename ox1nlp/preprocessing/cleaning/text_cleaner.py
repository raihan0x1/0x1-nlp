"""
Text cleaner for Indonesian text processing.
"""

import re

_HTML_BLOCK_PATTERN = re.compile(
    r"<(?P<tag>script|style)(?=\s|>)[^>]*(?<!/)>.*?(?:</(?P=tag)\s*>|$)",
    re.IGNORECASE | re.DOTALL,
)
_HTML_COMMENT_PATTERN = re.compile(r"<!--.*?-->", re.DOTALL)
_HTML_TAG_PATTERN = re.compile(r"<(?:[!?]|/?[a-zA-Z])[^>]*>")

# Comprehensive UTS #51 emoji pattern covering flags (regional indicators and
# subdivision tags), keycaps, text-default symbols with VS16, pictographs with
# optional skin-tone modifiers / VS16, and arbitrary ZWJ sequences.
_EMOJI_BASE = (
    r"["
    r"\u231A-\u231B"
    r"\u2328"
    r"\u23CF"
    r"\u23E9-\u23F3"
    r"\u23F8-\u23FA"
    r"\u25FD-\u25FE"
    r"\u2600-\u26FF"
    r"\u2700-\u27BF"
    r"\u2934-\u2935"
    r"\u2B05-\u2B07"
    r"\u2B1B-\u2B1C"
    r"\u2B50"
    r"\u2B55"
    r"\U0001F000-\U0001F02F"
    r"\U0001F0A0-\U0001F0FF"
    r"\U0001F170-\U0001F19A"
    r"\U0001F200-\U0001F2FF"
    r"\U0001F300-\U0001F5FF"
    r"\U0001F600-\U0001F64F"
    r"\U0001F680-\U0001F6FF"
    r"\U0001F700-\U0001F77F"
    r"\U0001F780-\U0001F7FF"
    r"\U0001F800-\U0001F8FF"
    r"\U0001F900-\U0001F9FF"
    r"\U0001FA00-\U0001FA6F"
    r"\U0001FA70-\U0001FAFF"
    r"]"
)
_EMOJI_VS16_REQUIRED = (
    r"["
    r"\u00A9\u00AE\u2122"
    r"\u203C\u2049\u2139"
    r"\u2194-\u2199\u21A9-\u21AA"
    r"\u24C2\u25AA-\u25AB\u25B6\u25C0\u25FB-\u25FC"
    r"\u3030\u303D\u3297\u3299"
    r"]\uFE0F"
)
_EMOJI_ATOM = (
    r"(?:"
    r"\U0001F3F4[\U000E0020-\U000E007E]+\U000E007F"
    r"|[\U0001F1E6-\U0001F1FF]{2}"
    r"|[0-9#*]\uFE0F?\u20E3"
    r"|"
    + _EMOJI_VS16_REQUIRED
    + r"|"
    + _EMOJI_BASE
    + r"(?:\uFE0F|[\U0001F3FB-\U0001F3FF]){0,2}"
    r")"
)
_EMOJI_PATTERN = re.compile(_EMOJI_ATOM + r"(?:\u200D" + _EMOJI_ATOM + r")*")

# Structured phone patterns (Indonesian mobile/landline, international +E.164,
# and parenthesized area codes) guarded against dates, IDs, and order numbers.
_INTL_PHONE = (
    r"(?<![\w/#-])\+[1-9](?:"
    r"\d{7,14}"
    r"|\d{0,2}[-\s.]?\(\d{1,4}\)[-\s.]?\d{2,8}(?:[-\s.]\d{2,5}){0,2}"
    r"|\d{0,2}(?:[-\s.]\d{1,4}){2,4}"
    r"|\d{0,2}[-\s.]\d{1,4}[-\s.]\d{5,8}"
    r"|\d{0,2}[-\s.]\d{6,12}"
    r")"
)
_ID_62_PHONE = (
    r"(?<![\w/#+-])62(?:"
    r"8\d{7,11}"
    r"|[-\s.]?8\d{1,3}(?:[-\s.]\d{2,5}){1,3}"
    r"|[-\s.]8\d{6,10}"
    r"|[-\s.](?:\([2-9]\d{1,2}\)|[2-9]\d{1,2})[-\s.]\d{3,4}(?:[-\s.]?\d{3,4})?"
    r")"
)
_ID_MOBILE_PHONE = (
    r"(?<![\w/#+-])08(?:"
    r"\d{8,11}"
    r"|\d{1,2}[-.\s]\d{3,5}[-.\s]\d{2,5}(?:[-.\s]\d{1,4})?"
    r"|\d{1,2}[-.\s]\d{6,9}"
    r")"
)
_PAREN_AREA_PHONE = (
    r"(?<![\w/#+-])(?:"
    r"\(0[2-9]\d{1,2}\)\s?\d{3,4}[-\s.]?\d{3,4}"
    r"|\([2-9]\d{2}\)\s?\d{3}[-\s.]?\d{4}"
    r")"
)
_ID_LANDLINE_PHONE = r"(?<![\w/#+-])0[2-9]\d{1,2}[-\s]\d{3,4}[-\s]?\d{3,4}"

_PHONE_CORE = (
    f"(?:{_INTL_PHONE}|{_ID_62_PHONE}|{_ID_MOBILE_PHONE}"
    f"|{_PAREN_AREA_PHONE}|{_ID_LANDLINE_PHONE})(?![\\w/-])"
)
_PHONE_PATTERN = re.compile(_PHONE_CORE)
_PHONE_REMOVE_PATTERN = re.compile(r"(?P<lead>[ \t]+)?(?P<phone>" + _PHONE_CORE + r")")


def strip_html(text: str) -> str:
    """Remove HTML script/style blocks, comments, and tags while preserving word boundaries."""
    result = _HTML_BLOCK_PATTERN.sub(" ", text)
    result = _HTML_COMMENT_PATTERN.sub(" ", result)
    result = _HTML_TAG_PATTERN.sub(" ", result)
    return re.sub(r"\s+", " ", result).strip()


def _is_valid_phone_length(phone: str, digits: str) -> bool:
    n = len(digits)
    if phone.startswith("+"):
        return 8 <= n <= 15
    if phone.startswith("62"):
        return 10 <= n <= 14
    if phone.startswith("08"):
        return 10 <= n <= 13
    return 9 <= n <= 12


class TextCleaner:
    """Clean and normalize Indonesian text."""

    def __init__(self, language: str = "indonesian", **kwargs):
        """Initialize text cleaner.

        Args:
            language: Language code
            **kwargs: Additional arguments
        """
        # Flags live in _flags so they do not shadow the methods of the same name.
        self._flags = {
            "remove_html": kwargs.get("remove_html", True),
            "remove_urls": kwargs.get("remove_urls", True),
            "remove_mentions": kwargs.get("remove_mentions", True),
            "remove_hashtags": kwargs.get("remove_hashtags", True),
            "remove_punctuation": kwargs.get("remove_punctuation", False),
            "remove_emoji": kwargs.get("remove_emoji", False),
            "remove_lowercase": kwargs.get("remove_lowercase", True),
            "remove_extra_spaces": kwargs.get("remove_extra_spaces", True),
            "remove_repeated_chars": kwargs.get("remove_repeated_chars", True),
            "remove_special_chars": kwargs.get("remove_special_chars", True),
            "remove_whitespace": kwargs.get("remove_whitespace", True),
            "remove_emails": kwargs.get("remove_emails", False),
            "remove_phones": kwargs.get("remove_phones", False),
            "remove_currency": kwargs.get("remove_currency", False),
            "remove_numbers": kwargs.get("remove_numbers", False),
        }

    def remove_urls(self, text: str, force: bool = False) -> str:
        """Remove URLs from text.

        Args:
            text: Input text
            force: Force remove URLs even if remove_urls flag is False

        Returns:
            Text with URLs removed
        """
        if not self._flags["remove_urls"] and not force:
            return text

        # Pattern untuk URL - replace with space to preserve word boundaries
        url_pattern = r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
        result = re.sub(url_pattern, " ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_mentions(self, text: str, force: bool = False) -> str:
        """Remove mentions (@username) from text.

        Args:
            text: Input text
            force: Force remove mentions even if remove_mentions flag is False

        Returns:
            Text with mentions removed
        """
        if not self._flags["remove_mentions"] and not force:
            return text

        # Pattern untuk mentions - replace with space to preserve word boundaries
        mention_pattern = r"@\w+"
        result = re.sub(mention_pattern, " ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_hashtags(self, text: str, force: bool = False) -> str:
        """Remove hashtags (#tag) from text.

        Args:
            text: Input text
            force: Force remove hashtags even if remove_hashtags flag is False

        Returns:
            Text with hashtags removed
        """
        if not self._flags["remove_hashtags"] and not force:
            return text

        # Pattern untuk hashtags - replace with space to preserve word boundaries
        hashtag_pattern = r"#\w+"
        result = re.sub(hashtag_pattern, " ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_punctuation(self, text: str, force: bool = False) -> str:
        """Remove punctuation from text.

        Args:
            text: Input text
            force: Force remove punctuation even if remove_punctuation flag is False

        Returns:
            Text with punctuation removed
        """
        if not self._flags["remove_punctuation"] and not force:
            return text

        # Pattern untuk punctuation - replace with space to preserve word boundaries
        punctuation_pattern = r"[^\w\s]"
        result = re.sub(punctuation_pattern, " ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_lowercase(self, text: str) -> str:
        """Convert text to lowercase.

        Args:
            text: Input text

        Returns:
            Lowercase text
        """
        if not self._flags["remove_lowercase"]:
            return text

        return text.lower()

    def remove_extra_spaces(self, text: str) -> str:
        """Remove extra whitespace from text.

        Args:
            text: Input text

        Returns:
            Text with extra spaces removed
        """
        if not self._flags["remove_extra_spaces"]:
            return text

        # Replace multiple spaces with single space
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def remove_repeated_chars(self, text: str) -> str:
        """Shorten 3+ repeated characters to two (e.g., 'bangetttt' -> 'bangett'); digits are kept.

        Args:
            text: Input text

        Returns:
            Text with repeated characters normalized
        """
        if not self._flags["remove_repeated_chars"]:
            return text

        # Digits are excluded: '2.000' and 'Rp1.500.000' are numbers, not elongated words.
        repeated_pattern = r"(\D)\1{2,}"
        return re.sub(repeated_pattern, r"\1\1", text)

    def remove_special_chars(self, text: str) -> str:
        """Remove special characters that are not alphanumeric or spaces.

        Args:
            text: Input text

        Returns:
            Text with special characters removed
        """
        # Keep alphanumeric, spaces, and common punctuation
        special_pattern = r'[^\w\s.,!?;:()"\'-]'
        result = re.sub(special_pattern, "", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_html(self, text: str, force: bool = False) -> str:
        """Remove HTML tags, script/style blocks, and comments from text.

        Args:
            text: Input text with HTML tags
            force: Force remove HTML even if remove_html flag is False

        Returns:
            Text with HTML tags and script/style blocks removed
        """
        if not self._flags["remove_html"] and not force:
            return text

        return strip_html(text)

    def remove_emoji(self, text: str, force: bool = False) -> str:
        """Remove emoji from text.

        Args:
            text: Input text with emoji
            force: Force remove emoji even if remove_emoji flag is False

        Returns:
            Text with emoji removed
        """
        if not self._flags["remove_emoji"] and not force:
            return text

        result = _EMOJI_PATTERN.sub(" ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_whitespace(self, text: str) -> str:
        """Clean whitespace characters.

        Args:
            text: Input text

        Returns:
            Text with cleaned whitespace
        """
        # Replace tabs, newlines, etc. with spaces
        text = re.sub(r"\t", " ", text)
        text = re.sub(r"\n", " ", text)
        text = re.sub(r"\r", " ", text)
        result = re.sub(r"\s+", " ", text).strip()
        return result

    def remove_emails(
        self, text: str, keep_text: bool = True, force: bool = False
    ) -> str:
        """Extract or remove email addresses from text.

        Args:
            text: Input text
            keep_text: If True, remove @ symbol from email but keep the text
                      If False, remove entire email
            force: Force cleaning even if remove_emails flag is False

        Returns:
            Text with emails processed
        """
        if not self._flags["remove_emails"] and not force:
            return text

        if keep_text:
            # Remove @ and . from emails but keep the text parts
            # More comprehensive pattern to handle various email formats
            email_pattern = r"([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+)\.([a-zA-Z]{2,})"
            result = re.sub(email_pattern, r"\1 \2 \3", text)
        else:
            # Remove entire email
            email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
            result = re.sub(email_pattern, "", text)

        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_phones(
        self, text: str, keep_numbers: bool = True, force: bool = False
    ) -> str:
        """Extract or remove phone numbers from text.

        Args:
            text: Input text
            keep_numbers: If True, remove formatting but keep numbers
                         If False, remove entire phone number
            force: Force cleaning even if remove_phones flag is False

        Returns:
            Text with phone numbers processed
        """
        if not self._flags["remove_phones"] and not force:
            return text

        if keep_numbers:

            def normalize_phone_match(match: re.Match[str]) -> str:
                phone = match.group(0)
                digits = re.sub(r"\D", "", phone)
                if not _is_valid_phone_length(phone, digits):
                    return phone
                prefix = "+" if phone.startswith("+") else ""
                return prefix + digits

            result = _PHONE_PATTERN.sub(normalize_phone_match, text)
        else:

            def remove_phone_match(match: re.Match[str]) -> str:
                lead = match.group("lead") or ""
                phone = match.group("phone")
                digits = re.sub(r"\D", "", phone)
                if not _is_valid_phone_length(phone, digits):
                    return match.group(0)
                end = match.end()
                # Avoid leaving an orphan space before trailing punctuation (e.g. "HP 0812-..., cek").
                if end == len(text) or text[end] in ",.;:!?":
                    return ""
                return lead

            result = _PHONE_REMOVE_PATTERN.sub(remove_phone_match, text)

        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_currency(
        self, text: str, keep_numbers: bool = True, force: bool = False
    ) -> str:
        """Clean currency symbols from text.

        Args:
            text: Input text
            keep_numbers: If True, remove currency symbols but keep numbers
                         If False, remove entire currency mentions
            force: Force cleaning even if remove_currency flag is False

        Returns:
            Text with currency processed
        """
        if not self._flags["remove_currency"] and not force:
            return text

        # The marker is required: a plain number ("2027", "15 persen") is not a currency amount.
        marker = r"(?:\b(?:Rp|IDR|USD)\.?|[$€£¥₹])\s?"
        if keep_numbers:
            result = re.sub(marker + r"(?=\d)", "", text, flags=re.IGNORECASE)
        else:
            amount = marker + r"\d+(?:[.,]\d+)*(?:,-)?"
            result = re.sub(amount, "", text, flags=re.IGNORECASE)

        result = re.sub(r"\s+", " ", result).strip()
        return result

    def remove_numbers(self, text: str, force: bool = False) -> str:
        """Remove numbers from text.

        Args:
            text: Input text
            force: Force remove numbers even if remove_numbers flag is False

        Returns:
            Text with numbers removed
        """
        if not self._flags["remove_numbers"] and not force:
            return text

        # Pattern untuk numbers - replace with space to preserve word boundaries
        number_pattern = r"\d+"
        result = re.sub(number_pattern, " ", text)
        result = re.sub(r"\s+", " ", result).strip()
        return result

    def get_options(self) -> dict:
        """Get current cleaning options.

        Returns:
            Dictionary of current options
        """
        return dict(self._flags)
