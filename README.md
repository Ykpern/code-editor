# Code Editor

The editor experiment separates text mutation and presentation from the history needed to recover a document. The aim is to see how a small editor can support changes without losing the original buffer.

[![Tests](https://github.com/Ykpern/code-editor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/code-editor/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/code-editor.git
cd code-editor
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Editing a three-line buffer

The fixture changes `return 1` to `return 2`, then inserts a comment. The final document contains both changes; the revision count is two and undo reconstructs the original text.

`text` is the initial document, `edits` specifies insert/replace/delete operations with one-based line addresses, and `query` supplies the search text.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "text": "def hello():\n    return 1",
  "edits": [
    {
      "operation": "replace",
      "line": 2,
      "text": "    return 2"
    },
    {
      "operation": "insert",
      "line": 3,
      "text": "# finish"
    }
  ],
  "query": "return"
}
```

- Final edited text: `"def hello():\n    return 2\n# finish"` (`text`)
- Number of recorded revisions: `2` (`engineering_analysis.revisions`)
- Undo recovered the original document: `true` (`engineering_analysis.undo_verified`)

## Keeping history separate from display

The text buffer finds matching lines and Python keyword spans. The edit session performs line-based changes and produces a before/after diff. The history manager stores immutable before/after snapshots for edits; undo moves a revision to a redo stack, and applying a new change clears redo.

Line addresses are interpreted by the edit operation before snapshots are stored. The history manager can independently restore a prior state without re-running the search or syntax-highlighting logic.

### Reversible editing session

The history manager maintains two stacks; new edits clear redo history, while undo and redo replay immutable snapshots.

```mermaid
flowchart TD
    A["Initial line buffer"] --> P{"Valid edit and line index?"}
    P -->|No| X["Reject invalid edit"]
    P -->|Yes| B{"Edit operation"}
    B -->|Insert| C["Insert at validated line"]
    B -->|Replace| D["Replace existing line"]
    B -->|Delete| E["Remove existing line"]
    C --> F["Capture before and after snapshots"]
    D --> F
    E --> F
    F --> G["Push revision to undo stack and clear redo"]
    G --> H{"More edits?"}
    H -->|Yes| P
    H -->|No| I["Undo each revision onto redo stack"]
    I --> J["Check equality with original buffer"]
    J --> K["Redo each revision onto undo stack"]
    K --> L["Check equality with final edited buffer"]
    L --> M["Report undo and redo verification"]
```

### Source paths

- [`text_buffer.py`](text_buffer.py) — Apply line changes and search. Code: `find_lines`, `keyword_spans`, `run`.
- [`edit_session.py`](edit_session.py) — Editor revision report (scenario orchestration). Code: `base_run`, `run`.
- [`history_manager.py`](history_manager.py) — Reconstruct with undo and redo. Code: `Revision`, `History`, `analyze`.

## Try another case

Replace two lines, insert another and search for a keyword; verify both undo and redo invariants.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_text_buffer.py
python test_edit_session.py
python test_server.py
python test_history_manager.py
python test_client.py
python test_batch_runner.py
```

[`test_history_manager.py`](test_history_manager.py) checks the sample invariants, including:

```python
self.assertTrue(report['undo_verified'])
self.assertTrue(report['redo_verified'])
```

## Known limitations

Snapshot history is easy to reason about but allocates copies. This is not a full syntax parser, incremental editor engine or collaborative service.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
