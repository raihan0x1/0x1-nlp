# Pipeline steps

A `Pipeline` takes a dict of `{step_name: True/False}`. There are 28 steps, and each example below is the output of that step alone.

## HTML and URLs

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `clean_html` | Remove HTML tags | `<b>Halo</b> dunia` | `Halo dunia` |
| `remove_urls` | Remove `http://` and `https://` URLs | `Cek https://example.com ya` | `Cek ya` |
| `clean_urls` | Remove the protocol, keep the rest | `Cek https://example.com ya` | `Cek example.com ya` |

`remove_html` is accepted as another name for `clean_html`.

## Mentions and hashtags

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `remove_mentions` | Remove mentions | `Halo @budi apa kabar` | `Halo apa kabar` |
| `clean_mentions` | Remove `@`, keep the username | `Halo @budi apa kabar` | `Halo budi apa kabar` |
| `remove_hashtags` | Remove hashtags | `Belajar #NLP yuk` | `Belajar yuk` |
| `clean_hashtags` | Remove `#`, keep the tag text | `Belajar #NLP yuk` | `Belajar NLP yuk` |

## Content removal

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `remove_emoji` | Remove emoji | `Mantap 👍 sekali` | `Mantap sekali` |
| `remove_punctuation` | Remove punctuation | `Halo, apa kabar?` | `Halo apa kabar` |
| `remove_numbers` | Remove digits | `Ada 25 orang` | `Ada orang` |
| `remove_emails` | Remove email addresses | `Kirim ke budi@example.com ya` | `Kirim ke ya` |
| `remove_phones` | Remove phone numbers | `Telepon 0812-3456-7890 ya` | `Telepon ya` |
| `remove_currency` | Remove amounts marked `Rp`, `IDR`, `USD`, `$`, `€`, `£`, `¥`, or `₹` | `Harganya Rp50.000 saja` | `Harganya saja` |

## Characters and spacing

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `remove_special_chars` | Remove symbols, keep `. , ! ? ; : ( ) " ' -` | `Diskon 50% & gratis*!` | `Diskon 50 gratis!` |
| `remove_extra_spaces` | Collapse whitespace to one space | `Halo    dunia` | `Halo dunia` |
| `remove_repeated_chars` | Shorten three or more repeats to two, except digits | `Mantappppp Rp1.500.000` | `Mantapp Rp1.500.000` |
| `remove_whitespace` | Turn tabs and newlines into single spaces | `Halo\tdunia\nbaru` | `Halo dunia baru` |
| `remove_lowercase` | Convert to lowercase | `Halo DUNIA` | `halo dunia` |

## Normalization

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `spell_corrector_sentence` | Replace slang and correct spelling, word by word | `gmn kabar lo?` | `bagaimana kabar kamu?` |
| `spell_corrector_word` | The same for text that is a single word | `gk` | `tidak` |
| `emoji_to_text` | Replace emoji with their Indonesian names | `Saya senang 😊` | `Saya senang wajah_tersenyum_dengan_mata_bahagia` |
| `text_to_emoji` | Replace emoji names with emoji | `wajah_gembira` | `😀` |

## Linguistics

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `stem` | Reduce words to their root and lowercase them | `Mereka bermain bola` | `mereka main bola` |
| `stopword` | Remove Indonesian stopwords | `Saya sedang belajar bahasa` | `belajar bahasa` |
| `tokenizer` | Split into a list of tokens | `Halo @budi, apa kabar?` | `['Halo', '@budi', ',', 'apa', 'kabar', '?']` |

## Replacement

| Step | What it does | Input | Output |
| :--- | :--- | :--- | :--- |
| `replace_email` | Replace emails with `<email>` | `Kirim ke budi@example.com ya` | `Kirim ke <email> ya` |
| `replace_link` | Replace `http://`, `https://`, and `www.` links with `<link>` | `Cek www.example.com ya` | `Cek <link> ya` |
| `replace_user` | Replace mentions with `<user>` | `Halo @budi apa kabar` | `Halo <user> apa kabar` |

## Order matters

Steps run in the order you write them in the dict.

- Put `clean_html` before any `replace_*` step. It removes everything between `<` and `>`, including the `<email>`, `<link>`, and `<user>` placeholders.
- Put `replace_email` or `remove_emails` before any mention step. Mention steps also match the `@example` part of an email.
- Put `tokenizer` last. It returns a list, and a step after it raises `TypeError`.

```python
from ox1nlp import Pipeline

text = "<b>Kirim</b> ke budi@example.com ya"
print(Pipeline({"clean_html": True, "replace_email": True})(text))
print(Pipeline({"replace_email": True, "clean_html": True})(text))
```

```text
Kirim ke <email> ya
Kirim ke ya
```

## Choosing steps

- **Social media:** use `clean_mentions` and `clean_hashtags` instead of `remove_*` to keep the words. `Pipeline.social()` does this.
- **Slang:** use `spell_corrector_sentence`.
- **Bag-of-words features:** combine `remove_lowercase`, `stopword`, and `stem`. `Pipeline.formal()` includes all three.
- **Anonymizing:** use the `replace_*` steps with `remove_phones`. `Pipeline.anonymize()` does this.

```python
from ox1nlp import Pipeline

pipeline = Pipeline({
    "remove_lowercase": True,
    "stopword": True,
    "stem": True,
})
print(pipeline("Saya sedang mengembangkan aplikasi pembelajaran online"))
print(pipeline("Mereka bermain musik dengan sangat menyenangkan"))
```

```text
kembang aplikasi ajar online
main musik senang
```

## Known limits

- `clean_html` removes tags only. Text inside `<script>` stays: `<script>alert('x')</script>Halo` becomes `alert('x') Halo`.
- `remove_urls` does not match links that start with `www.`; `replace_link` does.
- `remove_phones` matches any run of nine or more digits, spaces, dashes, and parentheses that ends in a digit. It also removes dates such as `12-12-2026` and ID numbers.
- `remove_emoji` misses flags and some symbols such as ⭐. It can leave an invisible variation selector after emoji such as ☀️ and ❤️.
- `spell_corrector_word` and `spell_corrector_sentence` replace an unknown word with the closest dictionary word, which can be wrong: `website` becomes `wesi`.
- `text_to_emoji` also matches single words from emoji names, so ordinary words can turn into emoji.
