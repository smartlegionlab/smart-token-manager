# Smart Token Manager

---

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![PyQt5](https://img.shields.io/badge/PyQt5-5.15-green?logo=qt)](https://pypi.org/project/PyQt5/)
[![qrcode](https://img.shields.io/badge/qrcode-8.2-blue)](https://pypi.org/project/qrcode/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04%20%7C%2024.04-orange?logo=ubuntu)](https://ubuntu.com)
[![License](https://img.shields.io/badge/License-BSD_3_Clause-lightgrey)](https://github.com/smartlegionlab/smart-token-manager/blob/master/LICENSE)
[![Project Status](https://img.shields.io/badge/Status-Stable-green)](https://github.com/smartlegionlab/smart-token-manager)
[![GitHub release (latest by date)](https://img.shields.io/github/v/release/smartlegionlab/smart-token-manager)](https://github.com/smartlegionlab/smart-token-manager/)
[![GitHub stars](https://img.shields.io/github/stars/smartlegionlab/smart-token-manager?style=social)](https://github.com/smartlegionlab/smart-token-manager/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/smartlegionlab/smart-token-manager?style=social)](https://github.com/smartlegionlab/smart-token-manager/network/members)
![GitHub top language](https://img.shields.io/github/languages/top/smartlegionlab/smart-token-manager)

---

Linux desktop application for storing API tokens and similar secrets without storing the tokens themselves. A record keeps the description, a public verification key and a list of coordinates. The token is rebuilt from the secret phrase when it is needed.

![Smart Token Manager](https://github.com/smartlegionlab/smart-token-manager/raw/master/data/images/smart-token-manager.png)

---

## Storage model

A record contains only metadata:

| Field          | Content                                                        |
|----------------|----------------------------------------------------------------|
| Description    | Human readable name, up to 255 characters                      |
| Public key     | SHA-256 derived verification key of the secret phrase          |
| Coordinates    | One counter value per token character, base36, `:` separated   |
| Algorithm      | Fingerprint of the encoding algorithm the record was made with |
| Created at     | Creation timestamp                                             |

The token length is not a separate field. It is the number of coordinates and is derived from them
on every load.

Not stored: the token, the secret phrase, the private key.

Records are immutable except the description. Supported operations: create, restore, edit the
description, delete. A record with the same public key and the same coordinates cannot be added
twice; the storage layer rejects the duplicate, and import skips it. Metadata transfer is done with
export/import, with the QR payload or by copying the storage file.

---

## How it works

Character set: 95 printable ASCII characters (`0x20` to `0x7E`), including the space character.

Encoding:

1. The secret phrase is expanded into a private key and a public key with SHA-256 chaining.
   Private key iterations: 15 to 30, public key iterations: 45 to 60, dynamic per secret.
2. For token position `i` the application computes `seed = SHA-256(private_key : i)` and unfolds it
   into an infinite deterministic character stream: `SHA-256(seed : 0)`, `SHA-256(seed : 1)`, and so
   on. Bytes below 190 are mapped to the character set through a fixed uniform table (each of the 95
   characters appears exactly twice) and the other bytes are skipped. This keeps the output uniform
   and identical on every platform.
3. The position is matched against that stream: repeated symbols are skipped, the first occurrences
   of the remaining symbols are counted. The counter value at which the needed token character
   appears is the coordinate of the position. Every position starts its own stream, so positions are
   independent.
4. Example: token `token_1234` gives 10 coordinates such as `2i:15:2m:1z:p:1k:5:26:2j:13`.

Decoding:

1. The public key is derived again from the entered secret phrase and compared with the stored one.
2. If the keys match, the private key rebuilds the stream of each position.
3. The coordinate of the position counts the stream forward to the same occurrence and reveals the
   character.

Properties of this matching:

- A stream is never exhausted: every printable character appears at some counter value.
- A coordinate is the number of accepted symbols before the character, not a distance in the raw
  byte stream. With 95 symbols the expected counter is about 4.2 and the memoryless cost is
  `log2(95)`, about 6.57 bits per coordinate.
- The token length does not affect the coordinate of a position: every position has its own stream.
  A coordinate is always below 95, the size of the character set. In practice the counter stays
  small: median around 4, 99th percentile around 40, observed maximum near 1000.
- The same secret phrase, the same position and the same stream give the same coordinate, so the
  token is restored exactly.
- Every record stores the algorithm fingerprint. Restoration refuses records created by a different
  encoder instead of returning a wrong token.
- Record creation always ends with a full restoration check. The record is stored only if the
  restored token is equal to the original, so a stored record is always restorable.
- The result does not depend on the platform: SHA-256, UTF-8 encoding of the internal strings, the
  character set, the mapping table and the iteration bounds are fixed constants. The same secret
  phrase, the same token and the same position give the same coordinates on any machine, and the
  same coordinates with the same secret phrase restore the same token.

---

## Limits

| Parameter        | Value                                                        |
|------------------|--------------------------------------------------------------|
| Secret phrase    | Minimum 12 characters, no upper limit, case sensitive        |
| Token            | 1 to 1024 characters, printable ASCII, space allowed         |
| Description      | 1 to 255 characters                                          |

Tokens longer than 1024 characters are not supported. The limit is defined by
`TokenAlphabet.MAX_TOKEN_LENGTH` and applies to the application as a whole.

---

## Requirements

- Python 3.8 or newer
- PyQt5 and qrcode for the desktop interface
- X11 or Wayland session for the desktop interface
- Windows and macOS are not supported: the storage path and the menu integration follow Linux
  conventions

---

## Research

The implementation confirms three research paradigms by the same author: the
[Pointer-Based Security Paradigm](https://smartlegionlab.github.io/research/pointer-based-security-paradigm.html),
the [Local Data Regeneration Paradigm](https://smartlegionlab.github.io/research/local-data-regeneration-paradigm.html)
and the [Position-Candidate-Hypothesis Paradigm](https://smartlegionlab.github.io/research/position-candidate-hypothesis-paradigm.html).

---

## Installation

One command:

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-token-manager/master/install.sh | bash
```

The installer clones the repository into a temporary directory, copies the application to
`~/.local/share/smart-token-manager`, creates a virtual environment, installs the dependencies,
adds the launcher `~/.local/bin/smart-token-manager`, registers the application menu entry and
removes the temporary clone. Your token records are not touched.

After installation:

```bash
smart-token-manager
```

The desktop shortcut can also be created later from the application:
`Tools -> Create desktop shortcut` (`Ctrl+Alt+S`). To create it during installation:

```bash
export STTM_CREATE_DESKTOP_SHORTCUT=1
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-token-manager/master/install.sh | bash
```

### Removal

One command:

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-token-manager/master/uninstall.sh | bash
```

The uninstaller removes the application directory, the launcher, the menu entry and the desktop
shortcut. Token records in `~/.config/smart_token_manager` are kept.

### From source

```bash
git clone https://github.com/smartlegionlab/smart-token-manager.git
cd smart-token-manager
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

This is a desktop application, not a library: it is not installed with `pip install .` and is not
published to PyPI. `./install.sh` works from a local checkout as well and installs a copy into
`~/.local/share/smart-token-manager`.

---

## Running

```bash
python app.py
```

The storage file is created on first write:

| Platform | Storage path                                  |
|----------|-----------------------------------------------|
| Linux    | `~/.config/smart_token_manager/tokens.json`   |

The file has mode `0600`. Writes are atomic: data is written to a temporary file, flushed and
renamed over the target.

---

## Usage

1. `Add`: enter a description, the token and the secret phrase.
2. `Get`: select a row, enter the secret phrase, the token is rebuilt and can be copied.
3. `Edit`: change the description. The coordinates, the public key and the creation time are kept, so the token is restored exactly as before.
4. `Delete`: remove the record. The token stays restorable as long as the secret phrase and the
   record data are available.
5. `Export` and `Import`: move records between devices as JSON.
6. `QR`: show a single record as a compact payload. The QR code fits short records; for long
   records use `Copy Payload` and `File -> Import payload`.

Application menu and desktop launcher:

- `Tools -> Create desktop shortcut` (`Ctrl+Alt+S`) creates a `.desktop` launcher for the
  application menu, for the desktop or for both. The dialog can also remove a launcher created by
  the application. Token records are not touched.

---

## Core usage

The encoding core has no GUI dependencies and can be used from scripts.

```python
from smart_token_manager import TokenMaster, TokenManager

record = TokenMaster.create_record(
    description="GitHub personal access token",
    token="ghp_0123456789abcdefghijklmnopqrstuvwxyz",
    secret="RiverStone-Lantern-42",
)

manager = TokenManager()
manager.add(record)

token = TokenMaster.restore_token(record, "RiverStone-Lantern-42")
```

Encoding of the separate layers:

```python
from smart_token_manager import TokenCodec, CoordinateCodec, KeyDerivation

public_key, coordinates = TokenCodec.encode("token_1234", "RiverStone-Lantern-42")
text = CoordinateCodec.to_text(coordinates)
token = TokenCodec.decode("RiverStone-Lantern-42", public_key, CoordinateCodec.from_text(text))

public_key = KeyDerivation.derive_public_key("RiverStone-Lantern-42")
assert KeyDerivation.verify_public_key("RiverStone-Lantern-42", public_key)
```

Transfer payloads:

```python
from smart_token_manager import TokenPayload

payload = TokenPayload.encode(record)
restored = TokenPayload.decode(payload)
```

Payload format: `STM1:` followed by URL-safe base64 of zlib compressed JSON of the record.

---

## Verification rules

- The public key is derived and compared with constant time comparison before any restoration.
- A mismatch raises `VerificationError`; no partial output is produced.
- The encoded coordinates are decoded once at creation time and compared with the source token.
  If the result differs, the record is not created.
- Duplicate records with identical public key and identical coordinates are rejected by the storage
  layer and skipped on import.
- Only the description can be changed. Coordinates, public key and creation time are
  never updated for an existing record.
- Coordinates are validated against the character set size on every load.

---

## Security notes

- There is no recovery mechanism. A lost secret phrase means a lost token.
- A single secret phrase can protect many records; coordinates are independent per record.
- The storage file, the export file and the QR payload contain no secret phrase, no private key and
  no token. They contain the public key, the coordinates and the description.
- Without the secret phrase the token cannot be rebuilt: the character stream of every position needs
  the private key, which is derived from the phrase. The metadata still reveals the token length (the
  number of coordinates) and, for each position, the counter at which the character appears in the
  stream of that position. A reader of the metadata can recompute that part of the stream, so treat
  the storage file as private metadata, not as public data.
- A weak secret phrase allows offline verification of guesses against the public key. Use a long
  phrase, never a dictionary word.
- Test restoration on a non essential token before production use.
- An out of range coordinate is always rejected. A coordinate that is valid but wrong restores a
  different token (probability 0.021 to hit the original character by chance with alphabet size 95),
  so integrity of the pointer matters. Export the storage file as a backup.

---

## Development

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m pytest -q
```

Coverage report:

```bash
python -m pytest -q --cov=smart_token_manager --cov-report=term-missing
```

Coverage of the encoding core, the storage layer and the record model is 87 to 100 percent per
module. The interface is covered by smoke tests for the dialogs and the record table.

The GUI tests run headless with `QT_QPA_PLATFORM=offscreen`. All tests use temporary directories:
the storage path is replaced for every test, so the real `~/.config/smart_token_manager` is never
read, written or removed. A dedicated test checks this isolation. The suite covers the key
derivation, the character streams, the coordinate codec, the payload, the storage with its error
paths, the record model, the description update, duplicate rejection, export, import and the
interface dialogs.

---

## Documentation and licensing of sources

Every source file starts with the same block:

```
# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
```

Data formats, limits, verification rules and security notes in this document describe the current
release. Property numbers come from `tests/test_paradigm_properties.py`.

---

## Disclaimer

By using this software, you agree to the full disclaimer terms.

Summary: software is provided "AS IS" without warranty. You assume all risks.

Full legal disclaimer: [DISCLAIMER.md](https://github.com/smartlegionlab/smart-token-manager/blob/master/DISCLAIMER.md)

---

## License

BSD 3-Clause License

Copyright (c) 2026, Alexander Suvorov

---

**Created by Alexander Suvorov**

[![GitHub](https://img.shields.io/badge/GitHub-@smartlegionlab-blue?logo=github)](https://github.com/smartlegionlab)

---

## Images

![Smart Token Manager](https://github.com/smartlegionlab/smart-token-manager/raw/master/data/images/smart-token-manager.png)
