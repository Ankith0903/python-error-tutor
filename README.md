# Python Error Tutor

A small chatbot that explains Python errors. Paste your code and the traceback, and it replies with four parts: **Error**, **Cause**, **Fix**, and **Tip**.

It is Qwen2.5-1.5B-Instruct with a LoRA adapter that I trained on 237 examples I generated with my own scripts. The adapter is in `models/adapter_v3b`.

## Example

Input:

```python
names = ["Ana", "Ben"]
print(names[2])
```

```
IndexError: list index out of range
```

The tutor's answer (shortened):

```
Error: IndexError
Cause: The list has only two elements, but you're trying to access the third one.
Fix:
names = ["Ana", "Ben"]
print(names[1])
Tip: Check how many items there are with len().
```

The fix stops the error but prints a different name than the code asked for. See Limitations.

## Screenshots

The first explanation:

![The tutor explaining an IndexError](docs/screenshot_answer.png)

A follow-up question in the same conversation:

![A follow-up answer about why the error happens](docs/screenshot_followup.png)

## Results

I compared the base model, with plain prompting, to three versions of the adapter. Correctness was hand-graded with the rule below. The adapter was chosen on the dev set. The final set was run once, after the choice.

| Model | Dev set (29 cases) | Final set (20 cases) |
|---|---|---|
| Base Qwen2.5-1.5B, plain prompt | 13 correct | 8 correct |
| Adapter v3a (3 epochs, lr 1e-4) | 13 correct | not run |
| **Adapter v3b (2 epochs, lr 1e-4), chosen** | **14 correct** | **10 correct** |
| Adapter v3c (3 epochs, lr 2e-4) | 12 correct | not run |

Format and length changed much more than correctness:

| | Base (dev) | Adapter v3b (dev) | Base (final) | Adapter v3b (final) |
|---|---|---|---|---|
| Answers with all four parts | 0 of 29 | 29 of 29 | 0 of 20 | 20 of 20 |
| Average words per answer | 157 | 31 | 128 | 29 |

**Grading rule (applied to every run):**
- **Correct:** the main fix fixes the bug, and nothing in the answer misstates the cause or gives a wrong output or fix.
- **Partly:** the main fix works, but the answer has a wrong claim, a misleading tip, or a wrong output.
- **Wrong:** the main fix does not fix the bug, or it only works by overwriting the input (for example `names = ["a"] * 3`) or by changing an index or divisor.

The script also checks whether the extracted fix runs without an error. I did not use that number for the results, because it counts fixes that overwrite the input as passing.

## Limitations

- **Small test sets.** The dev set has 29 cases and the final set has 20. A difference of one or two cases is within noise.
- **The final set is not fully independent.** I wrote it myself, in the same template style as the training data.
- **One grader.** I graded every answer by hand, so there is no second opinion on the Correct and Partly grades.
- **Template data.** The training examples come from 60 templates, so the model may only have learned those patterns.
- **Input-overwriting fixes.** The model often changes the data or an index to stop an error, for example `names[2]` to `names[1]`. That counts as wrong under the grading rule. My guess is that the training examples repeat the input line, which may teach this, but I have not tested that.
- **Long conversations.** The chat page keeps earlier messages, but the model was trained on single examples, so long follow-up chains may drift.
- **Not a teacher.** The explanations can be wrong. Check them before you trust them.
- **Running model code.** The scorer runs generated code in a temporary folder with a 10-second timeout. It is not a full sandbox, so only run harmless test cases.
- **Windows.** Transformers 5.x needs `triton` for its hub kernels, which is not available on Windows. Every model load in this project uses `use_kernels=False`.

## Setup

Tested on Windows with Python 3.13 and an NVIDIA RTX 5050 (8 GB VRAM).

```
git clone https://github.com/Ankith0903/python-error-tutor.git
cd python-error-tutor
```

Create the virtual environment:

```
python -m venv .venv
.venv\Scripts\activate
```

Install PyTorch with CUDA support first, following the instructions at pytorch.org. This project used torch 2.16.0 with CUDA 13.2. Then install the rest:

```
pip install -r requirements.txt
```

## Run it

Start the chat page:

```
streamlit run app\streamlit_app.py
```

Paste code and a traceback, click **Explain the error**, then ask follow-up questions in the box at the bottom.

Train the adapter (2 epochs, learning rate 1e-4, saves to `models\adapter_v3b`):

```
python src\train_v3.py v3b 2 1e-4
```

Run the evaluation (writes `results\v3b_dev.txt` and `results\v3b_final2.txt`):

```
python src\eval_v3.py v3b dev
python src\eval_v3.py v3b final2
```

Run the tests:

```
python -m unittest discover tests -v
```

## Project layout

- `app/` — the tutor (`tutor.py`) and the Streamlit page (`streamlit_app.py`)
- `src/` — dataset builder (`build_v3.py`), training (`train_v3.py`), evaluation (`eval_v3.py`), scorer (`scoring.py`)
- `data/` — training set (`train_v3.jsonl`, 237 examples), final set (`final2.jsonl`, 20 cases), and the older dev sets
- `models/` — the chosen adapter (`adapter_v3b`, tracked by Git) and the other adapter attempts (not tracked)
- `results/` — evaluation outputs for each run, as JSON lines and readable text
- `tests/` — 19 checks for the data, the question builder, and the scorer

## Licence

- **This project's code:** MIT. See [LICENSE](LICENSE).
- **Base model:** Qwen2.5-1.5B-Instruct, released under Apache 2.0. I checked the model card on 29 December 2026.
- **Adapter:** trained from Qwen2.5-1.5B-Instruct. It is derived from that model, so it carries the Apache 2.0 notice and attribution requirements.
- **Training data:** generated by the scripts in `src/`. It is not copied from another dataset.

This section explains the licences. It is not legal advice.
