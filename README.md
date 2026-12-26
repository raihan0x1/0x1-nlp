<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/raihan0x1/0x1-nlp/main/docs/banner-dark.webp">
  <img alt="raihan0x1/0x1-nlp — Configurable Indonesian NLP preprocessing in Python" src="https://raw.githubusercontent.com/raihan0x1/0x1-nlp/main/docs/banner-light.webp">
</picture>

<p align="center">
  <a href="https://pypi.org/project/0x1-nlp/"><img src="https://img.shields.io/pypi/v/0x1-nlp?style=flat-square&color=121A2E&label=pypi" alt="PyPI version"></a>
  <a href="https://pypi.org/project/0x1-nlp/"><img src="https://img.shields.io/pypi/pyversions/0x1-nlp?style=flat-square&color=121A2E&label=python" alt="Python versions"></a>
  <a href="https://github.com/raihan0x1/0x1-nlp/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/raihan0x1/0x1-nlp/ci.yml?branch=main&style=flat-square&label=CI&labelColor=121A2E" alt="CI"></a>
  <a href="https://github.com/raihan0x1/0x1-nlp/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-121A2E?style=flat-square" alt="MIT license"></a>
</p>

| Preset | Before | After |
| :--- | :--- | :--- |
| `social` | `Makasiiih @budi!! 😍 Resepnya enakkkk, cek https://example.com #MasakanRumah` | `Makasiih budi!! 😍 Resepnya enakk, cek MasakanRumah` |
| `formal` | `<p>Mereka sedang mengembangkan aplikasi pembelajaran bahasa! 😊</p>` | `kembang aplikasi ajar bahasa` |
| `anonymize` | `Hubungi budi@example.com atau @admin, HP 0812-3456-7890, cek www.example.com` | `Hubungi <email> atau <user>, HP, cek <link>` |

---

## Why 0x1NLP?

Indonesian social text mixes slang, stretched words, mentions, and links. 0x1NLP turns that cleanup into a list of named steps.

- **Your order is the run order.** A pipeline is a plain dict of step names. Steps run from top to bottom, and an unknown name raises an error.
- **The word lists ship with it.** 15,673 slang entries, 786 stopwords, 3,528 emoji names, and 78,888 dictionary words are inside the package. It makes no network calls.
- **One runtime dependency.** [PySastrawi](https://pypi.org/project/PySastrawi/) does the stemming. The rest is the Python standard library.

## Quick Start

Python 3.10 or newer:

```bash
pip install 0x1-nlp
```

Start from a preset:

```python
from ox1nlp import Pipeline

clean = Pipeline.social()
print(clean("Makasiiih @budi!! 😍 Resepnya enakkkk, cek https://example.com #MasakanRumah"))
```

```text
Makasiih budi!! 😍 Resepnya enakk, cek MasakanRumah
```

Or choose your own steps:

```python
from ox1nlp import Pipeline

pipeline = Pipeline({
    "clean_html": True,
    "spell_corrector_sentence": True,
})
print(pipeline("<p>gw udh coba, tp gk bisa dtg bsk</p>"))
```

```text
gue sudah coba, tetapi tidak bisa datang besok
```

## Presets

| Preset | What it does |
| :--- | :--- |
| `Pipeline.social()` | Drops HTML and URLs, keeps the text of mentions and hashtags, and shortens stretched letters to two. |
| `Pipeline.formal()` | Drops HTML, URLs, emoji, and punctuation, then lowercases, removes stopwords, and stems. |
| `Pipeline.anonymize()` | Replaces emails, links, and mentions with `<email>`, `<link>`, and `<user>`, and removes phone numbers. |

`anonymize` matches patterns only. It does not find names or street addresses, so review the output before you share sensitive data.

## Steps

| Group | Steps |
| :--- | :--- |
| **HTML and URLs** | `clean_html`, `remove_urls`, `clean_urls` |
| **Mentions and hashtags** | `remove_mentions`, `clean_mentions`, `remove_hashtags`, `clean_hashtags` |
| **Content removal** | `remove_emoji`, `remove_punctuation`, `remove_numbers`, `remove_emails`, `remove_phones`, `remove_currency` |
| **Characters and spacing** | `remove_special_chars`, `remove_extra_spaces`, `remove_repeated_chars`, `remove_whitespace`, `remove_lowercase` |
| **Normalization** | `spell_corrector_sentence`, `spell_corrector_word`, `emoji_to_text`, `text_to_emoji` |
| **Linguistics** | `stem`, `stopword`, `tokenizer` |
| **Replacement** | `replace_email`, `replace_link`, `replace_user` |

- [Pipeline steps](https://github.com/raihan0x1/0x1-nlp/blob/main/docs/steps.md): every step with an example, how to order them, and known limits.
- [API reference](https://github.com/raihan0x1/0x1-nlp/blob/main/docs/api.md): `Pipeline`, `DatasetLoader`, and the classes behind each step.

## Migrating from nahiarhdNLP

`0x1-nlp` replaces the `nahiarhdNLP` package. Change the dependency to `0x1-nlp>=1.7.0`, then change imports from `nahiarhdNLP` to `ox1nlp`.

---

## Contributing

Issues and pull requests are welcome. [Development](https://github.com/raihan0x1/0x1-nlp/blob/main/docs/development.md) covers setup, tests, and releases.

## License

[MIT](https://github.com/raihan0x1/0x1-nlp/blob/main/LICENSE). See the [changelog](https://github.com/raihan0x1/0x1-nlp/blob/main/CHANGELOG.md) for release notes.

By [Raihan Hidayatullah Djunaedi](https://github.com/raihan0x1) &middot; [PyPI](https://pypi.org/project/0x1-nlp/) &middot; Stemming by [Sastrawi](https://github.com/sastrawi/sastrawi)
