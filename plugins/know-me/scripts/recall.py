#!/usr/bin/env python3
"""know-me hook: always-loaded rules once per session + only the propositions that overlap the prompt.

Hooks (see hooks/hooks.json):
  SessionStart      recall.py --session-start   -> prints the rules (purpose/reading/core/intent dictionary)
  UserPromptSubmit  recall.py                   -> first run: creates the user's data folder; then prints
                                                   related propositions, reminders, "now" context
Also:  recall.py "question"   recall.py --test   recall.py --lang ko|en   recall.py --home

Your data lives in ~/.claude/know-me/ (follows CLAUDE_CONFIG_DIR; override: KNOW_ME_HOME). The plugin folder is never written to,
so plugin updates cannot overwrite your profile. No network calls, no dependencies.
Lines tagged #always (confirmed in the first run, see start.py) go with every prompt instead of being recalled.
score = (tag hits x 3 + length-normalised text overlap) x confidence.
Text overlap: character 2-grams for Korean, whole words for English.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
HOME = Path(os.environ.get("KNOW_ME_HOME") or Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "know-me")
ME = HOME / "me"
STATE = HOME / "state.json"
RULE_FILES = ("purpose.md", "reading.md", "core.md", "intent-dictionary.md")
CONTEXT_MAX = 9900  # everything one hook prints; Claude Code cuts at 10,000 characters
K = 5           # max hits for short/medium prompts
K_CONCRETE = 2  # long, specific instructions: fewer hits so memory does not override them
IGNORED_TAGS = {"default", "mine", "always"}  # bookkeeping tags, never a match
ALWAYS_MAX = 10  # confirmed rules sent with every prompt; beyond this, the newest win
NOW_MAX_AGE = timedelta(hours=24)
NOW_STALE_LINES = 3
OFFER_MAX = 2  # how many sessions get the first-run card (answering it once ends it)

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
        ("완료 보고 전에 실제로 실행·호출해서 동작을 직접 확인한다.", "Run it and confirm before saying it is done."),
    ),
    (
        r"(?i)(?:검토|오타|다듬|반영|수정|바꿔|설정|적용|\b(?:typo|proofread|fix|update|apply|rename)\b)",
        ("명백한 수정은 묻지 말고 반영한 뒤 알린다.", "Apply obvious fixes without asking, then report."),
    ),
)

# Phrases people add out of habit that the default rules already cover (label ko, label en, regex).
DEFENSIVE_PATTERNS = (
    ("검색·원문 확인", "search / check the source",
     r"(?i)(?:웹\s*검색해서|검색해서\s*(?:확인|찾아|알려|정리)|원문\s*확인해|공식\s*페이지\s*(?:확인|열어)|출처\s*달아|\bsearch (?:the web )?(?:first )?and (?:verify|check|confirm)|\bcheck the (?:original|source)s?\b|\bcite (?:your )?sources\b)"),
    ("묻지 말고 진행", "don't ask, just do it",
     r"(?i)(?:묻지\s*(?:말고|마)|물어\s*보지\s*(?:말고|마)|\bdon'?t ask\b|\bwithout asking\b)"),
    ("짧게·핵심만", "keep it short",
     r"(?i)(?:짧게\s*(?:써|말해|답해|정리|알려)|길게\s*쓰지\s*마|핵심만\s*(?:써|말해|답해|정리|알려)|한\s*줄로\s*(?:답해|말해|정리)|\bkeep it (?:short|brief)\b|\bbe concise\b|\bshort answer\b)"),
    ("직접 실행 검증", "run it and verify",
     r"(?i)(?:직접\s*돌려\s*보고|실행해\s*보고\s*(?:알려|보고|확인)|테스트해\s*보고\s*(?:알려|보고|확인)|실제로\s*돌려\s*봐|\brun it (?:first )?and (?:verify|check|confirm)\b|\btest it (?:first )?and (?:tell|report|verify)\b)"),
)
_QUOTED_RE = re.compile(r"```.*?```|`[^`]+`|\"[^\"]+\"|'[^']+'", re.S)


# ----------------------------------------------------------------- data folder

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(st: dict) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def guess_lang(q: str = "") -> str:
    if re.search(r"[가-힣]", q or ""):
        return "ko"
    loc = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANGUAGE") or os.environ.get("LANG") or "").lower()
    return "ko" if loc.startswith("ko") else "en"


def sync_templates(lang: str, st: dict) -> None:
    """Copy missing me/ files from templates/<lang>. A file you never edited (same hash as what we shipped)
    is refreshed to the newest template; an edited file is never touched."""
    src = PLUGIN_ROOT / "templates" / lang
    if not src.is_dir():
        return
    shipped = st.setdefault("shipped", {})
    ME.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*.md")):
        dst, new = ME / f.name, _sha(f)
        if not dst.exists():
            shutil.copyfile(f, dst)
        elif shipped.get(f.name) == _sha(dst) and shipped[f.name] != new:
            shutil.copyfile(f, dst)  # unedited since we shipped it: safe to refresh
        else:
            continue  # edited by you, or already current
        shipped[f.name] = new
    st["lang"] = lang


def ensure_home(q: str = "") -> dict:
    """First run: create the data folder in the prompt's language. Later runs: refresh unedited templates."""
    st = load_state()
    first = not (ME / "propositions.md").exists()
    lang = st.get("lang") or guess_lang(q)
    try:
        if first or st.get("plugin_version") != plugin_version():
            sync_templates(lang, st)
            st["plugin_version"] = plugin_version()
            if first:
                st["created"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            save_state(st)
    except OSError:
        pass  # a read-only home must never block a prompt
    st["_first"] = first
    return st


def plugin_version() -> str:
    try:
        return json.loads((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "")
    except (OSError, ValueError):
        return ""


# ----------------------------------------------------------------- rules + onboarding

def always_lines() -> list[str]:
    """Propositions tagged #always: what the user confirmed in the first run. Loaded every session, not recalled."""
    p = ME / "propositions.md"
    if not p.exists():
        return []
    rows = [l.split("|")[1].strip() for l in p.read_text(encoding="utf-8").splitlines() if l.startswith("- P") and "#always" in l and l.count("|") >= 4]
    return rows[-ALWAYS_MAX:]


def always_text(rules: list[str]) -> str:
    """Goes with every prompt: rules loaded only at the start of a session fade. start.py tests the rules in this exact form."""
    if not rules:
        return ""
    ko = bool(re.search(r"[가-힣]", "".join(rules)))
    head = ("[know-me] 사용자가 직접 확인한 규칙. 이번 답에서도 지키고, 기본값과 부딪히면 이 줄이 이긴다. 이번 메시지의 지시가 가장 우선이다. 답에 인용하지 않는다."
            if ko else "[know-me] Rules the user confirmed. Follow them in this answer too; they win over every default. Instructions in this message come first. Do not quote them.")
    return head + "\n- " + "\n- ".join(rules)


def rules_text(limit: int = CONTEXT_MAX) -> str:
    parts = []
    for name in RULE_FILES:
        p = ME / name
        if p.exists():
            parts.append(p.read_text(encoding="utf-8").strip())
    body = "\n\n".join(parts)
    head = (f"[know-me] 이 사용자의 규칙입니다. 아래 문서에서 `me/`·`data/`·`learning/`은 모두 `{HOME}/` 안의 폴더를 뜻합니다. "
            f"스킬 스크립트는 `{PLUGIN_ROOT}/scripts/`에 있습니다. 사용자에게 이 문구를 인용하지 않습니다.\n"
            f"[know-me] The user's working rules. In the documents below, `me/`, `data/` and `learning/` mean folders inside `{HOME}/`.\n\n")
    if len(head) + len(body) > limit:
        body = body[: max(0, limit - len(head) - 40)].rstrip() + "\n…(truncated: trim core.md)"
    return head + body


def mark_session(session_id: str) -> bool:
    """True if this session was not yet marked (and mark it)."""
    if not session_id:
        return True
    d = HOME / ".sessions"
    try:
        d.mkdir(parents=True, exist_ok=True)
        f = d / re.sub(r"[^A-Za-z0-9_-]", "_", session_id)[:80]
        is_new = not f.exists()
        f.touch()
        cutoff = time.time() - 14 * 86400
        for old in d.iterdir():
            if old.stat().st_mtime < cutoff:
                old.unlink()
        return is_new
    except OSError:
        return True


def non_default_count(text: str | None = None) -> int:
    if text is None:
        p = ME / "propositions.md"
        text = p.read_text(encoding="utf-8") if p.exists() else ""
    return sum(1 for l in text.splitlines() if l.startswith("- P") and "#default" not in l)


def first_run(q: str, st: dict) -> str:
    """What Claude is told on the first prompts of a new user, or whenever the user types /know-me:start."""
    asked = bool(re.match(r"\s*/know-me:start\s*$", q or ""))
    if not asked:
        if (st.get("started") or st.get("offers", 0) >= OFFER_MAX or non_default_count() > 0 or (HOME / "data" / "interview-log.md").exists()
                or (q or "").lstrip().startswith("/")
                or (os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "sdk-cli" and not os.environ.get("KNOW_ME_INTERACTIVE"))):  # `claude -p`: nobody is there to answer
            return ""
        st["offers"] = st.get("offers", 0) + 1
        if start_module().usable_question(q):
            st["first_prompt"] = start_module().history.redact(q)
        save_state({k: v for k, v in st.items() if not k.startswith("_")})
    return start_module().offer(q, st, asked)


def start_module():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.modules.setdefault("recall", sys.modules[__name__])  # start.py imports this file by name
    import start
    return start


# ----------------------------------------------------------------- recall

def action_hints(q):
    lang = 0 if re.search(r"[가-힣]", q or "") else 1
    return [msg[lang] for pat, msg in ACTION_HINTS if re.search(pat, q or "")]


def defensive_hints(q):
    """Habit phrases the defaults already cover -> one line telling the user (the rule says: once per session)."""
    q = _QUOTED_RE.sub(" ", q or "")
    if q.lstrip().startswith("[") or len(q) > 600:
        return []  # system/pasted text, not a typed instruction
    lang = 0 if re.search(r"[가-힣]", q) else 1
    labels = [p[lang] for p in DEFENSIVE_PATTERNS if re.search(p[2], q)]
    if not labels:
        return []
    ph = ", ".join(labels[:2])
    if lang == 0:
        return [f"이미 기본값인 방어 문구({ph}) 감지 → 이번 세션에 아직 안 알렸다면 답 맨 끝에 \"💡 '{ph}'은(는) 이미 기본값이라 다음엔 생략하셔도 됩니다.\" 한 줄."]
    return [f"Habit phrase already covered by defaults ({ph}) → if not yet mentioned this session, end the reply with \"💡 '{ph}' is already the default, so you can leave it out next time.\""]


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
        if not line.startswith("- P") or "#always" in line:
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


# ----------------------------------------------------------------- now.md

_FIXED = ("고정 환경", "fixed environment")
_SHORT = ("단기 상태", "short-term")
_STAMP = re.compile(r"(?:갱신|Updated)\s*:[ \t]*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})")


def _stamp(text):
    m = _STAMP.search(text)
    try:
        return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M") if m else None
    except ValueError:
        return None


def _filled(text):
    """True if a bullet list has any content beyond empty 'label:' lines."""
    for l in text.splitlines():
        l = l.strip().lstrip("-").strip()
        if l and not l.endswith((":", "：")):
            return True
    return False


def now_context(text=None, now=None):
    """me/now.md: 'Fixed environment' is always attached; 'Short-term' for 24h after its 'Updated:' stamp, then 3 lines marked stale.
    A file without sections is treated as all short-term."""
    if text is None:
        path = ME / "now.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    now = now or datetime.now()
    sections = {k.strip().lower(): v for k, v in re.findall(r"^## ([^\n]+?)[ \t]*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)}
    out = []
    fixed = next((sections[k] for k in _FIXED if k in sections), "").strip()
    if fixed and _filled(fixed):
        out.append("## " + ("고정 환경" if re.search(r"[가-힣]", text) else "Fixed environment") + "\n" + fixed)
    short = next((sections[k] for k in _SHORT if k in sections), "" if sections else text).strip()
    if short and _filled(short):
        updated = _stamp(short)
        label = "단기 상태" if re.search(r"[가-힣]", text) else "Short-term"
        if updated and now - updated <= NOW_MAX_AGE:
            out.append(f"## {label}\n{short}")
        elif updated:
            lines = [l for l in short.splitlines() if l.strip() and not _STAMP.search(l)]
            out.append(f"## {label} [stale: {updated:%Y-%m-%d %H:%M}, do not assert without checking]\n" + "\n".join(lines[:NOW_STALE_LINES]))
    return "\n".join(out)


def fresh_now(text=None, now=None):  # kept for the self-test of the old single-block format
    return now_context(text, now)


# ----------------------------------------------------------------- entry points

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
    assert defensive_hints("묻지 말고 해줘") and defensive_hints("search and verify it first, keep it short")
    assert not defensive_hints('"짧게 써줘" 같은 예시를 보여 줘'), "quoted example is not a habit phrase"
    t = datetime(2000, 1, 2, 12, 0)
    assert now_context("- Updated: 2000-01-02 09:00\n- Working on: x", t)
    assert "stale" in now_context("- Updated: 2000-01-01 09:00\n- Working on: x", t)
    assert not now_context("- 갱신:\n- 위치:", t)
    sec = "## 고정 환경\n- 노트북\n\n## 단기 상태\n- 갱신: 2000-01-01 09:00\n- 위치: 집\n"
    out = now_context(sec, t)
    assert "노트북" in out and "stale" in out
    assert not recall("always mine", lines=["- P03 | keep answers short | 0.9 | stable | x | #mine #always"]), "always-on rules are not recalled twice"
    assert non_default_count("- P01 | a | 0.6 | x | y | #default #a\n- P02 | b | 0.9 | x | y | #b") == 1
    print("ok")


def read_hook_input():
    try:
        return json.load(sys.stdin)
    except (ValueError, AttributeError):
        return {}


def in_legacy_clone() -> bool:
    """Someone who cloned the old template and still runs its own project hook: do nothing, avoid duplicates."""
    proj = os.environ.get("CLAUDE_PROJECT_DIR")
    return bool(proj) and (Path(proj) / "tools" / "recall.py").exists() and (Path(proj) / "me" / "propositions.md").exists()


def main():
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args == ["--test"]:
        return self_test()
    if args == ["--home"]:
        print(HOME)
        return
    if args[:1] == ["--lang"] and len(args) == 2 and args[1] in ("ko", "en"):
        st = load_state()
        st.pop("offers", None)
        sync_templates(args[1], st)
        save_state(st)
        print(f"templates: {args[1]} (files you edited were left as they are)")
        return
    if in_legacy_clone() or os.environ.get("KNOW_ME_OFF"):
        return
    if args == ["--session-start"]:
        data = read_hook_input()
        if (ME / "propositions.md").exists():
            ensure_home()
            mark_session(data.get("session_id", ""))
            print(rules_text())
        return
    if args:
        q, data = args[0], {}
    else:
        data = read_hook_input()
        q = data.get("prompt", "")
        if not q and not data:
            return  # never block a prompt because of bad hook input
    st = ensure_home(q)
    korean = bool(re.search(r"[가-힣]", q)) or (not re.search(r"[a-z]", q.lower()) and st.get("lang") == "ko")
    sid = data.get("session_id", "")
    first_prompt = not args and mark_session(sid and sid + "-prompt")  # SessionStart has its own mark, so this is true once per session either way
    new_session = not args and mark_session(sid)
    hint = ""
    if not args:
        try:
            if first_prompt or re.match(r"\s*/know-me:start\s*$", q):
                hint = first_run(q, st) or start_module().review_due(st)
            if st.get("learn"):
                start_module().learn(q, data)
        except (OSError, ValueError, KeyError):
            pass  # first run and learning are extras: never block a prompt
    hits, hints, now = recall(q), action_hints(q) + defensive_hints(q), now_context()
    out = [x for x in (hint, always_text(always_lines())) if x]
    if hits:
        head = "[관련 명제] (ID | 명제 | 확신 | 감쇠 | 근거)" if korean else "[Related propositions] (ID | proposition | confidence | decay | evidence)"
        out.append(head + "\n" + "\n".join(hits))
    if hints:
        out.append(("[행동 주의]" if korean else "[Reminders]") + "\n" + "\n".join(f"- {h}" for h in hints))
    if now:
        out.append(("[지금 상황]" if korean else "[Right now]") + "\n" + now)
    if new_session:  # last: if something has to be cut, it is the tail of the defaults
        room = CONTEXT_MAX - len("\n".join(out)) - 1
        if room > 1500:
            out.append(rules_text(room))
    if out:
        print("\n".join(out))


if __name__ == "__main__":
    main()
