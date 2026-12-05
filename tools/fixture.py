"""Fixture page + bank exercising every question type; kept out of the real site."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def build(site):
    bank = {"pass": 0.8, "questions": [
      {"type": "order", "prompt": "Order", "items": ["one", "two", "three"], "why": {"two": "two goes second"}},
      {"type": "sort", "prompt": "Sort", "bins": ["allow", "deny"], "items": [
         {"text": "ls", "bin": "allow", "misconception": "ls only reads"}, {"text": "rm -rf ~", "bin": "deny", "misconception": "deletes everything"}]},
      {"type": "faulty-line", "prompt": "Find it", "lines": [{"text": "ok", "why": "fine"}, {"text": "bad", "faulty": True}]},
      {"type": "match", "prompt": "Match", "pairs": [{"left": "a", "right": "A", "misconception": "a is A"}, {"left": "b", "right": "B"}]}]}
    (site / "assets/data/fixture.json").write_text(json.dumps(bank))
    # Four choice questions with fixed answers: "Qn right" is correct, "Qn wrong" shows "Misconception n". Used for scoring, XP and result-line checks.
    choice = {"pass": 0.8, "questions": [
      {"type": "choice", "prompt": f"Question {n}", "explain": f"Explanation {n}", "options": [
         {"text": f"Q{n} right", "correct": True}, {"text": f"Q{n} wrong", "misconception": f"Misconception {n}"}]} for n in (1, 2, 3, 4)]}
    (site / "assets/data/fixture-choice.json").write_text(json.dumps(choice))
    footer = (ROOT / "assets/html/footer.html").read_text()
    page = '<!doctype html><link rel="stylesheet" href="assets/css/rpg.css"><body><div data-ao-test="%s" data-xp="%d"></div>' + footer
    (site / "fixture.html").write_text(page % ("fixture", 100))
    (site / "fixture-choice.html").write_text(page % ("fixture-choice", 500))


