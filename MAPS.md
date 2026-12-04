# Shared morphology maps

The decoding tables (part of speech, case, tense, …) live in a single source of truth:

`src/sp_morph_decoder/data/morph_maps.json`

- **Python** loads this file at import time (`sp_morph_decoder.decoder`).
- **JavaScript** embeds the same tables inside `javascript/SP-Morph-decode.html` and `docs/index.html`.

After editing the JSON, regenerate the JS map blocks:

```shell
python scripts/sync_morph_maps.py
```

CI runs the same script with `--check` so the three copies cannot silently drift.
