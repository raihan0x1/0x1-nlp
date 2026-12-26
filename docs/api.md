# API reference

```python
from ox1nlp import DatasetLoader, Pipeline
```

## Pipeline

`Pipeline(config)` takes a dict of `{step_name: True/False}`. [Pipeline steps](https://github.com/raihan0x1/0x1-nlp/blob/main/docs/steps.md) lists every name. A config that is not a dict raises `TypeError`, and an unknown step raises `ValueError`.

| Member | Result |
| :--- | :--- |
| `Pipeline.social()`, `Pipeline.formal()`, `Pipeline.anonymize()` | A pipeline with preset steps |
| `process(text)` or `pipeline(text)` | The processed string, or a list of tokens when `tokenizer` is the last step |
| `update_config(new_config)` | Merges the new steps into the pipeline |
| `get_enabled_steps()` | A list of the enabled step names, in run order |
| `Pipeline.get_available_steps()` | A dict of `{step_name: description}` |
| `Pipeline.get_available_steps_by_category()` | A dict of `{category: [step_name, ...]}` |

```python
from ox1nlp import Pipeline

pipeline = Pipeline({"clean_html": True, "remove_urls": True})
text = "<p>Cek https://example.com sekarang!</p>"
print(pipeline.process(text))

pipeline.update_config({"remove_punctuation": True})
print(pipeline.process(text))
print(pipeline.get_enabled_steps())
print(len(Pipeline.get_available_steps()))
print(list(Pipeline.get_available_steps_by_category()))
```

```text
Cek sekarang!
Cek sekarang
['clean_html', 'remove_urls', 'remove_punctuation']
28
['text_cleaning_html', 'text_cleaning_urls', 'text_cleaning_social', 'text_cleaning_content', 'text_cleaning_normalization', 'text_normalization', 'linguistic_processing', 'text_replacement']
```

## DatasetLoader

Each method reads one bundled dataset and returns a list.

| Method | Items | Count |
| :--- | :--- | ---: |
| `load_stopwords_dataset()` | `str` | 786 |
| `load_slang_dataset()` | `{"slang", "formal"}` | 15,673 |
| `load_emoji_dataset()` | `{"emoji", "name_id", "alias", "aliases"}` | 3,528 |
| `load_wordlist_dataset()` | `str` | 78,888 |

```python
from ox1nlp import DatasetLoader

loader = DatasetLoader()
print(loader.load_stopwords_dataset()[:5])

slang = {row["slang"]: row["formal"] for row in loader.load_slang_dataset()}
print(slang["gw"], slang["yg"], slang["dgn"])

print(loader.load_emoji_dataset()[0])
```

```text
['abis', 'ada', 'adalah', 'adanya', 'adapun']
gue yang dengan
{'emoji': '😀', 'name_id': 'wajah_gembira', 'alias': 'wajah_gembira_bahagia_muka_senang', 'aliases': ['wajah', 'gembira', 'bahagia', 'muka', 'senang']}
```

`DatasetLoader(datasets_dir=...)` reads files with the same names from another directory. A missing file gives an empty list.

## Classes behind the steps

Use these when you need one operation without a pipeline. All of them live under `ox1nlp.preprocessing`.

| Class | Module | Methods |
| :--- | :--- | :--- |
| `TextCleaner` | `cleaning.text_cleaner` | `remove_*` |
| `TextCleanerWord` | `cleaning.text_cleaner_word` | `clean_*` |
| `TextReplace` | `cleaning.text_replace` | `replace_email`, `replace_link`, `replace_user` |
| `SpellCorrector` | `normalization.spell_corrector` | `correct_word`, `correct_sentence` |
| `EmojiConverter` | `normalization.emoji` | `emoji_to_text_convert`, `text_to_emoji_convert` |
| `Stemmer` | `linguistic.stemmer` | `stem` |
| `StopwordRemover` | `linguistic.stopword` | `remove_stopwords`, `is_stopword` |
| `Tokenizer` | `tokenization.tokenizer` | `tokenize` |

`EmojiConverter` and `StopwordRemover` start empty. Call `_load_data()` once before you use them directly; a pipeline does this for you.

```python
from ox1nlp.preprocessing.linguistic.stemmer import Stemmer
from ox1nlp.preprocessing.linguistic.stopword import StopwordRemover
from ox1nlp.preprocessing.normalization.emoji import EmojiConverter
from ox1nlp.preprocessing.normalization.spell_corrector import SpellCorrector
from ox1nlp.preprocessing.tokenization.tokenizer import Tokenizer

spell = SpellCorrector()
print([spell.correct_word(word) for word in ["sya", "tdk", "org", "yg"]])
print(spell.correct_sentence("knp gk dtg?"))

stemmer = Stemmer()
print([stemmer.stem(word) for word in ["kebahagiaan", "pembelajaran", "menyenangkan"]])

stopword = StopwordRemover()
stopword._load_data()
print(stopword.remove_stopwords("Mereka akan pergi ke pasar besok pagi"))

emoji = EmojiConverter()
emoji._load_data()
print(emoji.emoji_to_text_convert("Hari ini cerah ☀️"))

print(Tokenizer().tokenize("Email: test@example.com, web: https://example.com"))
```

```text
['saya', 'tidak', 'orang', 'yang']
kenapa tidak datang?
['bahagia', 'ajar', 'senang']
pergi pasar pagi
Hari ini cerah matahari
['Email', ':', 'test@example.com', ',', 'web', ':', 'https://example.com']
```
