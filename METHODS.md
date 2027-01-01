# Reproduction notes

[Overview](README.md) · [Score verification](notebooks/01_verify.ipynb) · [Recognition from public audio](notebooks/02_reproduce.ipynb)

## Running in Colab

Each notebook works on its own. Download the raw notebook from GitHub, open [Colab](https://colab.research.google.com/) and select it from the upload tab. Alternatively, open the notebook through Colab’s GitHub tab.

The full notebook mounts your Drive, creates an isolated Python environment and downloads the original inputs into temporary runtime storage. Review the code before granting access. It writes checkpoints and results under `My Drive/Speech QA/Runs/`. Keep several GB free for temporary files and outputs. The captured environment used Linux x86_64, Python 3.13.18, two CPU workers and 16 prompt pairs per batch. [requirements.txt](reference/requirements.txt) records the original inference environment. Colab supplies the host environment, including plotting. The notebook pins the main dependencies and logs the resolved environment for each run.

1. Run `SMOKE` first. Expect 72 verified decodes and no effect estimates. A successful smoke test checks the pipeline, including both distances and both takes.
2. Run `FULL` with the same worker and batch settings. Expect 30,936 rows per room, 92,808 total, six primary contrasts and three follow-up review counts. The final analysis writes `review_queue.csv` and includes it in `results.zip`. The figure `contrasts.png` is saved separately.
3. If disconnected, rerun all cells with the same settings and replicate label. Completed batches are checked before reuse. A different Python environment, package list, source digest or run configuration produces a new run directory. Avoid concurrent writers. Change `REPLICATE` for an independent run.
4. Compare your `review_queue.csv` to [queue.csv](reference/queue.csv). The notebook reports whether the counts agree. To check an extracted full run from the repository root, use `python review.py --run /path/to/extracted/results`. It reads the three room score CSVs. Supply `--out new_file.csv` to keep a copy of your computed counts.
5. Inspect [ALL_summary.csv](reference/ALL_summary.csv) alongside your summary. Filter to rows with a nonempty `family_low` for the six primary comparisons. For differences, compare the input checksums, software versions, source hashes, paired PCM hashes and scoring modes. Keep any discrepant run for review. CPU kernels, worker scheduling or version changes may affect recognition. Exact agreement is a check, not a condition for reporting a run.

The original run ID was `FULL_rep01_6f67b0fd2cf82e57`. The publication notebook uses a fresh label and output directory. Its inference and scoring scripts match the three original source hashes in [protocol.json](reference/protocol.json). The final review-list calculation was added after the original run. The expected counts are used only for comparison.

## Inputs and measurement

- [Alghamdi and colleagues, The Grid Audio-Visual Lombard Speech Corpus](https://doi.org/10.5281/zenodo.3736465). Audio and metadata only. Of 2,700 speaker–prompt groups, 121 failed the paired label check and one lacked a required file. The remaining 2,578 pairs span 54 speakers.
- [RWTH Aachen AIR v1.4](https://www.iks.rwth-aachen.de/en/research-new/tools-downloads/databases/aachen-impulse-response-database/). Measured responses from the office, stairway and Aula Carolina. Channel 0. The office used a bare receiver, the others a dummy head. The comparison is within each room.
- [Vosk small US English 0.15](https://alphacephei.com/vosk/models). The same model runs with its default decoding graph and with a 51-word GRID list. The full word list is in the notebook’s stimuli.py cell.
- [Sherpa-ONNX Zipformer Small English, 2023-06-26](https://huggingface.co/csukuangfj/sherpa-onnx-zipformer-small-en-2023-06-26/tree/main). Int8 transducer, greedy decoding. Neither default system receives the task list. Each retains its own learned and built-in constraints.

The manifest records source URLs and checksums. Obtain assets directly from their publishers under their respective terms. No source audio, room responses, model weights, user credentials or raw transcripts are included. The saved score check remains available if source downloads move.

### Signal path

The four conditions are A (plain 1 m), B (same plain take 3 m), C (Lombard 1 m) and D (same Lombard take 3 m). Headphone noise elicited the second delivery. This comparison includes ordinary take variation. It cannot isolate a speaker's natural response to distance.

The notebook resamples the impulse responses from 48 to 16 kHz, removes each speech waveform’s mean, convolves it with the measured response and retains the original duration plus 10,922 samples. It matches RMS to 0.04 within each quartet, except one high-peak pair at 0.032 in the hall and stairwell. The run checks for clipping and identical 16-bit PCM hashes across decoders. Level matching removes natural level differences. The room simulation does not model a complete physical recording chain.

### Two questions, two denominators

**Original decoder control.** Keep every pair and give each speaker equal weight. A correct score requires exactly one digit word in the transcript and it must match the prompt’s fifth character. Nondigit words are ignored. In percentage points, A − B is plain-take distance loss, C − D is Lombard distance loss, A − D mixes distance and delivery, and B − D is the extra loss from switching performances at 3 m. The interaction is (A − B) − (C − D).

Compare B − D for default Vosk against restricted Vosk and Zipformer in each room. Use 50,000 paired speaker resamples, seed 12345, and two-sided percentile intervals with a Bonferroni adjustment across six comparisons. The reference summary includes unadjusted intervals, a permissive homophone check and an analysis excluding the high-peak pair. Only the exact primary contrasts have family-adjusted bounds. No default Vosk versus Zipformer contrast excludes zero after adjustment. This does not establish model equivalence or isolate architecture.

**Exploratory follow-up.** Keep A-correct pairs common to both Vosk settings in each room. Flag B errors under each setting. Count each eligible clip once and divide the number of disagreements by that room’s eligible count. The review percentages are descriptive and have no listening labels. The original intervals do not apply to them. Conditioning on joint success at 1 m selects a subset of the corpus.

### Reference files

[paired_scores.csv](reference/paired_scores.csv) has one row per matched speaker–prompt pair. Speaker indices preserve grouping. Each room column is a **12-character string** in default Vosk, restricted Vosk, Zipformer order, with A B C D within each decoder. Read as text to retain leading zeros. A 1 denotes a correct digit. The quick notebook embeds the same rows without the header for offline use. It omits source identifiers, text and audio. The reference summary stores all 540 original summary rows, including sensitivity checks that require fresh transcripts or original pair IDs to recompute. The quick notebook verifies the primary estimates and the screen.

The independent unit for the bootstrap is the speaker. The 92,808 scores are repeated measurements.
