# Code Editor

[![Tests](https://github.com/Ykpern/code-editor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/code-editor/actions/workflows/tests.yml)

The editor experiment separates text mutation and presentation from the history needed to recover a document. The aim is to see how a small editor can support changes without losing the original buffer.

## How it works

The text buffer finds matching lines and Python keyword spans. The edit session performs line-based changes and produces a before/after diff. The history manager stores immutable before/after snapshots for edits; undo moves a revision to a redo stack, and applying a new change clears redo.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/code-editor.git
cd code-editor
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`text` is the initial document, `edits` specifies insert/replace/delete operations with one-based line addresses, and `query` supplies the search text.

| Field | Shape in the fixture |
| --- | --- |
| `text` | string |
| `edits` | array (2 items; object) |
| `query` | string |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `text` | Final edited text | `"def hello():\n    return 2\n# finish"` |
| `engineering_analysis.revisions` | Number of recorded revisions | `2` |
| `engineering_analysis.undo_verified` | Undo recovered the original document | `true` |

The `engineering_analysis` section comes from `history_manager.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Replace two lines, insert another and search for a keyword; verify both undo and redo invariants.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`text_buffer.py`](text_buffer.py) | Apply line changes and search. |
| [`edit_session.py`](edit_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`history_manager.py`](history_manager.py) | Reconstruct with undo and redo. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `history_manager.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_history_manager.py`](test_history_manager.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['undo_verified'])
self.assertTrue(report['redo_verified'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_text_buffer.py
python test_edit_session.py
python test_server.py
python test_history_manager.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Snapshot history is easy to reason about but allocates copies. This is not a full syntax parser, incremental editor engine or collaborative service.
