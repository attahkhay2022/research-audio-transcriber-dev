import json
from research_transcriber.storage import stamp, atomic_json, write_csv
from research_transcriber.speakers import attribution
from research_transcriber.exporter import export

def test_timestamp():
    assert stamp(3540) == "00:59:00"
    assert stamp(9305) == "02:35:05"

def test_speaker():
    assert attribution(0, 4, [(0, 3, "A"), (3, 4, "B")]) == ("A", True)
    assert attribution(8, 9, []) == ("Unknown", False)

def test_checkpoint(tmp_path):
    p = tmp_path / "checkpoint.json"
    atomic_json(p, {"next": 10, "rows": []})
    assert json.loads(p.read_text())["next"] == 10
    assert not p.with_suffix(".tmp").exists()

def test_export(tmp_path):
    from docx import Document
    rows = [{"start": 3540, "end": 3543, "speaker": "SPEAKER_00", "voice_label": "Speaker (voice uncertain)", "english": "Synthetic test dialogue.", "notes": "Review"}]
    export(rows, tmp_path, "Synthetic test", partial=True)
    write_csv(tmp_path / "review.csv", rows)
    content = "\n".join(p.text for p in Document(tmp_path / "Transcript.docx").paragraphs)
    assert "00:59:00" in content and "Synthetic test dialogue." in content and "PARTIAL" in content
    assert json.loads((tmp_path / "Transcript.json").read_text()) == rows
