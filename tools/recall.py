#!/usr/bin/env python3
"""Pull only the propositions that overlap the prompt (a minimal take on GUM's Retrieve step).

Usage: echo '{"prompt":"..."}' | recall.py   (UserPromptSubmit hook)
       recall.py "question"  |  recall.py --test
score = (tag hits x 3 + length-normalised text overlap) x confidence. No dependencies.
Text overlap: character 2-grams for Korean, whole words for English.
"""
import json, re, sys
from datetime import datetime, timedelta
from pathlib import Path

ME = Path(__file__).resolve().parent.parent / "me"
K = 5           # max hits for short/medium prompts
K_CONCRETE = 2  # long, specific instructions: fewer hits so memory does not override them
IGNORED_TAGS = {"default"}  # bookkeeping tag, never a match

STOPWORDS = set(
    "about after also been before being could does from have into just like more most only "
    "other over should some such than that their them then there these they this what when "
    "where which while will with would your want make made please".split()
)

CONCRETE_PATTERNS = (
    r"```",
    r"https?://",
    r"(?i)(?:조건\s*:|주의\s*:|1단계\s*:|규칙\s*:|형식\s*:|constraints?\s*:|step\s*1\s*:|rules?\s*:|format\s*:)",
    r"(?i)(?:하지\s*마|금지|제외|만\s*(?:해|알려|보여|추려)|\bdo not\b|\bdon't\b|\bonly\b|\bexcept\b)",
    r"(?i)(?:\d+\s*(?:개|가지|월|시|분|년|items?|days?|hours?|minutes?|GB|MB))",
    r"(?i)(?:예를\s*들어|구체적으로|\bfor example\b|\bspecifically\b)",
)

# One-line reminders injected before the answer, for failures that tend to repeat.
ACTION_HINTS = (
    (
        r"(?i)(?:설치|이전|구현|만들어|시연|연동|세팅|배포|빌드|훅|스크립트|\b(?:install|deploy|implement|build|migrate|set ?up|script)\b)",
        ("완료 보고 전에 실제로 실행해 확인한다.", "Run it and confirm before saying it is done."),
    ),
    (
        r"(?i)(?:검토|오타|다듬|반영|수정|바꿔|설정|적용|\b(?:typo|proofread|fix|update|apply|rename)\b)",
        ("명백한 수정은 묻지 말고 반영한 뒤 알린다.", "Apply obvious fixes without asking, then report."),
    ),
)


def action_hints(q):
    lang = 0 if re.search(r"[가-힣]", q or "") else 1
    return [msg[lang] for pat, msg in ACTION_HINTS if re.search(pat, q or "")]


def features(s):
    """(Korean 2-grams, English words)"""
    s = s.lower()
    ko = "".join(re.findall(r"[가-힣]+", s))
    grams = {ko[i:i + 2] for i in range(len(ko) - 1)}
    words = {w[:6] for w in re.findall(r"[a-z]{4,}", s) if w not in STOPWORDS}
    return grams, words


def tag_matches(tag, q_low):
    t = tag.lower()
    if t in IGNORED_TAGS:
        return False
    if t.isascii():
        # word start; short tags (ai, app) must be whole words, longer ones allow suffixes
        end = r"(?![a-z0-9])" if len(t) <= 3 else ""
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(t)}{end}", q_low))
    if len(t) == 1:  # one Korean syllable: whole word only
        return bool(re.search(rf"(?<![가-힣a-z0-9]){re.escape(t)}(?![가-힣a-z0-9])", q_low))
    if len(t) == 2:  # leading boundary; trailing particles are fine
        return bool(re.search(rf"(?<![가-힣a-z0-9]){re.escape(t)}", q_low))
    return t in q_low


def is_concrete_prompt(q):
    q = (q or "").strip()
    sents = [s for s in re.split(r"[.!?\n]+", q) if s.strip()]
    cues = sum(1 for pat in CONCRETE_PATTERNS if re.search(pat, q))
    return (len(q) >= 160 and (len(sents) >= 3 or cues >= 1)) or cues >= 2


def recall(q, k=None, lines=None):
    if lines is None:
        path = ME / "propositions.md"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    q_low = q.lower()
    qg, qw = features(q)
    concrete = is_concrete_prompt(q)
    limit = k if k is not None else (K_CONCRETE if concrete else K)
    min_score = 2.4 if concrete else 1.1
    # longer prompts overlap by chance more often, so grow the denominator with length
    denom = 4.0 + max(0, len(qg) + 2 * len(qw) - 35) / 18.0

    out = []
    for line in lines:
        if not line.startswith("- P"):
            continue
        f = [x.strip() for x in line[2:].split("|")]
        conf = re.search(r"\d*\.?\d+", f[2]) if len(f) >= 4 else None
        if not conf:
            continue  # malformed line: skip rather than break the hook
        tags = re.findall(r"#(\S+)", f[-1])
        pg, pw = features(f[1])
        overlap = (len(qg & pg) + 2 * len(qw & pw)) / denom
        s = (3.0 * sum(tag_matches(t, q_low) for t in tags) + overlap) * float(conf.group())
        if s >= min_score:
            out.append((-s, line[2:]))
    # Plain text overlap. If it misses too often, move to embeddings.
    return [line for _, line in sorted(out)[:limit]]


def fresh_now(text=None, now=None):
    """me/now.md, if its 'Updated:' / '갱신:' stamp is less than 24h old."""
    if text is None:
        path = ME / "now.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    m = re.search(r"(?:갱신|Updated)\s*:[ \t]*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", text)
    if not m:
        return ""
    try:
        stamp = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M")
    except ValueError:
        return ""
    return text.strip() if (now or datetime.now()) - stamp < timedelta(hours=24) else ""


def self_test():
    lines = [
        "- P01 | 같은 문제가 두 번 나오면 원인 구조를 본다 | 0.6 | 지속 | 기본값 | #default #버그 #반복",
        "- P02 | When the same bug shows up again, look at the cause | 0.6 | stable | default | #default #bug #ai",
    ]
    assert recall("같은 버그가 또 나왔어", lines=lines)[0].startswith("P01")
    assert recall("this bug happened again", lines=lines)[0].startswith("P02")
    assert not recall("he said we should wait by default", lines=lines), "tag false positive"
    assert action_hints("please install the hook")
    assert not action_hints("오늘 점심 뭐 먹지")
    t = datetime(2000, 1, 2, 12, 0)
    assert fresh_now("- Updated: 2000-01-02 09:00", t)
    assert not fresh_now("- Updated: 2000-01-01 09:00", t)
    assert not fresh_now("- 갱신:\n- 위치:", t)
    print("ok")


def main():
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--test"]:
        return self_test()
    if len(sys.argv) > 1:
        q = sys.argv[1]
    else:
        try:
            q = json.load(sys.stdin).get("prompt", "")
        except (ValueError, AttributeError):
            return  # never block a prompt because of bad hook input
    korean = bool(re.search(r"[가-힣]", q))
    hits, hints, now = recall(q), action_hints(q), fresh_now()
    if hits:
        head = "[관련 명제] (ID | 명제 | 확신 | 감쇠 | 근거)" if korean else "[Related propositions] (ID | proposition | confidence | decay | evidence)"
        print(head + "\n" + "\n".join(hits))
    if hints:
        print(("[행동 주의]" if korean else "[Reminders]") + "\n" + "\n".join(f"- {h}" for h in hints))
    if now:
        print(now)


if __name__ == "__main__":
    main()
