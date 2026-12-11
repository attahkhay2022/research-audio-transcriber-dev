# Development roadmap

## Sprint 1 — establish a working baseline
- [x] Split the earlier single-file prototype into modules.
- [x] Add CLI, editable packaging, Git ignore and synthetic unit tests.
- [ ] Run a 30–60 second consented English sample on Windows CPU; inspect timestamps and Word output.
- [ ] Run a 5+ minute sample, interrupt, resume and check boundary duplication/omission.
- [ ] Pin a tested dependency lock for Windows and document model download failures.

## Sprint 2 — bilingual recognition
- [ ] Build a small manually verified English/Twi code-switching test set (private).
- [ ] Validate Kasanoma and Nebula model loading, preprocessing and generation settings.
- [ ] Compare baseline vs candidates with WER/CER where applicable and bilingual human review of translation adequacy.
- [ ] Improve language routing, retain source speech text and add explicit translation provenance.

## Sprint 3 — speaker attribution
- [ ] Validate Community-1 on a multi-speaker recording; compare turn boundaries with manual labels.
- [ ] Improve word-level speaker alignment and overlap detection.
- [ ] Add manual speaker mapping and uncertain voice labels; avoid assuming participant IDs.

## Sprint 4 — research document workflow
- [ ] Add in-app audio playback and segment review editor.
- [ ] Add validated merge of separate recordings/segments with offsets and overlap checks.
- [ ] Add batch queue and export template settings.
- [ ] Improve streaming memory usage and failure recovery for multi-hour recordings.

## Definition of done for first recording
Complete timeline processed; every uncertain speech passage flagged; Twi reviewed by a competent speaker; speaker identifiers reviewed; no duplicate or missing segments knowingly introduced; final English Word export matches reference style.
