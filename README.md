# Which recordings need a second listen?

**RJ Sabouhi · Independent audio engineering study · January 2027**

**[Read the one-page study (PDF)](RJ_Sabouhi_Audio_QA.pdf)**

Before asking someone to repeat a take, I want to know why it entered the review queue. I replayed identical audio through Vosk with two vocabulary settings. In a simulated hall, **547 of 1,555 eligible clips (35.2%)** changed review status.

A flag here means the recognizer missed the target digit under a specific scoring rule. No listener judged these clips for audible defects. This is an exploratory test of a proposed screening rule.

## Check the result

[![Verify the scores in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/rjsabouhi/speech-qa-decoder-control/blob/main/notebooks/01_verify.ipynb) **Verify saved scores** · No model downloads

[![Reproduce from audio in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/rjsabouhi/speech-qa-decoder-control/blob/main/notebooks/02_reproduce.ipynb) **Reproduce from speech** · CPU and Drive checkpoints

**Fastest path.** Download or clone this repository. In its root, run the following with Python 3.11 or newer. It reads the paired scores, checks all three rooms against [queue.csv](reference/queue.csv) and needs no packages, credentials or network access.

```sh
python review.py
```

**Inspect the analysis.** [01_verify.ipynb](notebooks/01_verify.ipynb) includes the score data and saved output. Open it in Jupyter or upload the notebook to [Colab](https://colab.research.google.com/). Run all cells with Python and NumPy (reference version 2.3.5). It recalculates the review counts and six speaker-bootstrap contrasts without running speech recognition.

**Start from speech.** Upload [02_reproduce.ipynb](notebooks/02_reproduce.ipynb) to Colab. Use a CPU runtime and your own Google Drive for checkpoints. Leave the first cell on `SMOKE` and run all cells for a 72-decode system check. Then change `MODE` to `FULL` and run all cells again. The full run downloads about 900 MB of public inputs and performs 92,808 decodes. The smoke test also requires the downloads. Budget several hours for FULL. The recorded run spanned about 12½ hours including interruptions. [Setup, recovery and expected outputs](METHODS.md#running-in-colab).

## What changed?

I rendered each plain take at simulated distances of 1 m and 3 m. Within each room I kept only clips where both settings recognized the digit correctly at 1 m. I then compared errors at 3 m with Vosk's default graph and a 51-word task list. A clip changes status if exactly one setting flags it.

- **Office** — 251 of 1,592 changed (15.8%).
- **Stairwell** — 334 of 1,591 changed (21.0%).
- **Aula Carolina** — 547 of 1,555 changed (35.2%).

In the hall, default Vosk flagged 596 clips and the task list flagged 151. Only 100 overlapped. Switching to the task list removed 496 clips and added 51 others. The net drop was 445. The number that changed status was 496 + 51 = 547. Each room has its own eligible set.

## What I would do before requesting a retake

1. Record one performance on synchronized near and far channels. Save the raw files and log mic position, gain and any automatic processing.
2. Replay a fixed reference set under both scoring configurations. Compare which clips enter and leave review.
3. Ask two independent listeners to inspect blinded samples flagged by both, either alone and neither. If a word ending sounds cut off, compare both channels at the same timestamp. Request a retake only when the recording fails the agreed specification.

This listening pilot remains untested. The counts cannot establish which decoder catches more actual defects or how much review time a team would save.

## Why I changed the design

My first comparison gave Vosk a task-specific word list while Zipformer used its standard decoder. I added default Vosk to isolate the effect of the grammar setting within one recognizer. In the hall, that change shifted the estimated difference between two performances by **−4.61 percentage points** (adjusted interval −7.90 to −1.38). This is a separate, speaker-weighted contrast. The review-list exercise came later and uses only one performance per prompt.

[Methods, data sources and limitations](METHODS.md) · [All original summary estimates](reference/ALL_summary.csv) · [Original run manifest](reference/protocol.json)

Independent public-data study. The simulated screen makes no claim about any employer’s internal workflow.
