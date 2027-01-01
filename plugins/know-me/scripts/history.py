"""Find the moments you corrected an AI, in conversations already on this computer. No network, no model call.

Used by start.py (only after you agree) and by collect.py. Reading is capped; secrets are masked before anything is
stored or shown to a model. A "moment" is: what you asked -> the end of the AI's answer -> what you said back.
"""
from __future__ import annotations

import glob
import json
import os
import re
import time
import zipfile
from pathlib import Path

MAX_FILES = 200        # newest conversations with at least one reply from you
MAX_BYTES = 500_000_000  # mostly tool output, skipped quickly
MAX_SECONDS = 12
MAX_PER_SESSION = 3
MAX_MOMENTS = 16
SAID_MAX = 500         # longer messages are usually new instructions, not corrections


def projects_dir() -> Path:
    """Where Claude Code keeps conversations (KNOW_ME_HISTORY: another folder of the same shape)."""
    base = os.environ.get("KNOW_ME_HISTORY")
    return Path(base) if base else Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def history_files() -> list[Path]:
    """Newest first. Looks at names, sizes and dates only; opens nothing."""
    out = []
    for p in glob.glob(str(projects_dir() / "*" / "*.jsonl")):
        proj = os.path.basename(os.path.dirname(p))
        if "claude-mem-observer" in proj or "-var-folders-" in proj:
            continue
        try:
            st = os.stat(p)
        except OSError:
            continue
        if st.st_size > 2000:
            out.append((st.st_mtime, st.st_size, Path(p)))
    return [p for _, _, p in sorted(out, key=lambda x: -x[0])]


# ------------------------------------------------------------------ masking

_SECRETS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S), "[key]"),
    (re.compile(r"\b(?:sk|pk|rk|ghp|gho|ghs|ghu|glpat|xox[abeprs]|hf|npm|pypi|AIza|ya29|whsec)[-_A-Za-z0-9.]{12,}"), "[key]"),
    (re.compile(r"\bgithub_pat_\w{20,}|\b(?:AKIA|ASIA)[A-Z0-9]{12,}"), "[key]"),
    (re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}(?:\.[\w-]+)?"), "[key]"),
    (re.compile(r"(?i)\b(bearer|basic)\s+[\w.~+/=-]{8,}"), r"\1 [key]"),
    (re.compile(r"(?i)(://[^\s:/@]+:)[^\s@]+@"), r"\1[password]@"),
    (re.compile(r"(?i)((?:pass(?:word|wd|phrase)?|pwd|secret|token|api[_ -]?key|access[_ -]?key|credential|pin)\w*[\"']?\s*(?:[:=]|\bis\b)\s*[\"']?)[^\s\"',;]{3,}"), r"\1[secret]"),
    (re.compile(r"((?:비밀번호|비번|암호|패스워드|인증번호|토큰|시크릿|(?:api|에이피아이)?\s*키)(?:는|은|이|가)?\s*[:=]?\s*)[\"']?[A-Za-z0-9!@#$%^&*._+/=~-]{4,}", re.I), r"\1[secret]"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+\w"), "[email]"),
    (re.compile(r"\b\d{6}\s?-\s?[1-8]\d{6}\b"), "[id number]"),
    (re.compile(r"(?<![\d.])(?:\d[ -]?){13,19}(?![\d.])"), "[number]"),
    (re.compile(r"(?<!\d)(?:\+\d{1,3}[ -]?)?\(?\d{2,4}\)?[ -]\d{3,4}[ -]\d{4}(?!\d)"), "[phone]"),
    # long mixed token with letters and digits: probably a key. Paths and plain words are left alone
    (re.compile(r"(?<![\w/.-])(?=[A-Za-z0-9_+=-]*\d)(?=[A-Za-z0-9_+=-]*[A-Za-z])[A-Za-z0-9_+=-]{28,}(?![\w/])"), "[key]"),
]


def redact(text: str) -> str:
    for pat, rep in _SECRETS:
        text = pat.sub(rep, text)
    return text


# ------------------------------------------------------------------ reading conversations -> (role, text, date)

INTERRUPT = "\0interrupted"
_NOISE = re.compile(r"<(system-reminder|command-\w+|local-command-\w+|ide_\w+|task-notification)\b.*?</\1>", re.S)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def _clean_user(t: str) -> str:
    if "[Request interrupted" in t:
        return INTERRUPT
    t = _NOISE.sub("", t).strip()
    return "" if t.startswith(("<", "/", "Caveat:", "This session is being continued", "[know-me")) else t


def parse_code_lines(lines, live: bool = False) -> list[tuple[str, str, str]]:
    """Claude Code transcript lines. Skips sub-agents, tool output, hook text and (unless it is the conversation going on now) `claude -p` automation."""
    out = []
    for line in lines:
        if '"type":"user"' not in line and '"type":"assistant"' not in line and '"type": "' not in line:
            continue
        if len(line) > 200_000:
            continue  # pasted images, huge tool output
        try:
            d = json.loads(line)
        except ValueError:
            continue
        kind, msg = d.get("type"), d.get("message")
        if kind not in ("user", "assistant") or not isinstance(msg, dict):
            continue
        if d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary") or (d.get("entrypoint") == "sdk-cli" and not live):
            continue
        t = _text(msg.get("content"))
        if kind == "user":
            t = _clean_user(t)
        if t.strip():
            out.append((kind, t.strip(), (d.get("timestamp") or "")[:10]))
    return out


def read_code_file(path: Path, tail: int = 0, live: bool = False) -> list[tuple[str, str, str]]:
    with open(path, "rb") as fh:
        if tail:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - tail))
        data = fh.read()
    return parse_code_lines(data.decode("utf-8", "ignore").splitlines(), live)


def _day(ts) -> str:
    if isinstance(ts, (int, float)):
        return time.strftime("%Y-%m-%d", time.localtime(ts))
    return str(ts or "")[:10]


def read_export(path: str | Path) -> list[list[tuple[str, str, str]]]:
    """ChatGPT or claude.ai data export: the .zip as downloaded, or its conversations*.json."""
    path = Path(path).expanduser()
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:  # read in memory, nothing is unpacked to disk
            blobs = [z.read(n) for n in z.namelist() if re.search(r"(^|/)conversations[^/]*\.json$", n)]
    else:
        blobs = [path.read_bytes()]
    convs = []
    for b in blobs:
        data = json.loads(b.decode("utf-8", "ignore"))
        for c in data if isinstance(data, list) else data.get("conversations", []):
            turns = []
            if c.get("mapping"):  # ChatGPT: a tree; follow the branch the user ended on
                m, node, chain = c["mapping"], c.get("current_node"), []
                while node and node in m and len(chain) < 5000:
                    chain.append(m[node].get("message"))
                    node = m[node].get("parent")
                for msg in reversed([x for x in chain if x]):
                    role = (msg.get("author") or {}).get("role")
                    parts = (msg.get("content") or {}).get("parts") or []
                    t = "\n".join(p for p in parts if isinstance(p, str)).strip()
                    if role in ("user", "assistant") and t and not (msg.get("metadata") or {}).get("is_visually_hidden_from_conversation"):
                        turns.append((role, t, _day(msg.get("create_time") or c.get("create_time"))))
            for msg in c.get("chat_messages", []):  # claude.ai
                t = (msg.get("text") or _text(msg.get("content"))).strip()
                if t:
                    turns.append(("user" if msg.get("sender") == "human" else "assistant", t, _day(msg.get("created_at"))))
            if turns:
                convs.append(turns)
    return convs


# ------------------------------------------------------------------ "no, that's not it"

_STRONG = re.compile(
    r"^(?:아니|아뇨|ㄴㄴ|놉|노노)(?!\S*(?:면|어도|지만))|그게\s*아니|그\s*(?:뜻|말|얘기|소리)[이은가]?\s*(?:아니|아닌)|내\s*말은|(?:내가|제가)\s*(?:말한|원한|물어본|물은|부탁한|시킨)"
    r"|(?:했|하라고|달라고|말했|그랬)\S{0,2}잖아|왜\s*(?:자꾸|또|맘대로|마음대로|멋대로)|몇\s*번을?\s*말|너무\s*(?:길|짧|뻔|어려|어렵|복잡|많)|뻔한|됐다(?:더니|면서|며|고\s*했)"
    r"|(?:확인|테스트|실행|검색)도?\s*(?:안\s*하|안\s*해|안\s*했|하지\s*않)|묻지\s*(?:말|마|않)|물어\s*보지\s*(?:말|마|않)|맘대로|마음대로|멋대로"
    r"|^(?:no|nope|nah)\b(?!\s*(?:problem|worries|need|idea|thanks|rush|that'?s (?:fine|ok|good)))"
    r"|\bnot what i\b|\bthat'?s not (?:what|it|right|how)\b|\bi (?:meant|already (?:said|told)|told you|said|asked (?:for|you))\b|\b(?:way |far )?too (?:long|short|verbose|wordy|generic|vague|complicated|much)\b"
    r"|\byou (?:didn'?t|did not|forgot|ignored|missed|keep|never|said (?:it|this))\b|\bwhy (?:did|are|do) you\b|\bstop \w+ing\b|\bwithout (?:asking|checking|testing)\b|\bdon'?t ask\b",
    re.I,
)
_WEAK = re.compile(
    r"말고|하지\s*마|다시\s*(?:해|써|정리|설명|만들|봐)|(?:안|못)\s*(?:됐|되|돼|됨|고쳐)|틀렸|틀린|이해가?\s*안|무슨\s*(?:말|소리)|그냥|한\s*줄로|짧게|구체적"
    r"|\bactually\b|\binstead\b|\bagain\b|\bstill\b|\bwrong\b|\bjust (?:give|tell|do|answer|show)\b|\bdon'?t\b|\brevert\b|\bundo\b|\bshorter\b|\bgeneric\b|\bspecific\b",
    re.I,
)
# about how to work, not about one file: these turn into reusable rules
_GENERAL = re.compile(
    r"자꾸|매번|항상|늘|앞으로|다음부터|제발|몇\s*번|너무\s*(?:길|짧|뻔|어려|어렵|복잡|많)|뻔한|묻지|물어\s*보|마음대로|맘대로|멋대로|확인|됐다"
    r"|\balways\b|\bnever\b|\bevery time\b|\bkeep\b|\bfrom now on\b|\bnext time\b|\btoo \w+\b|\bgeneric\b|\bask(?:ing)?\b|\bcheck\b|\btest(?:ed|ing)?\b|\bverif|\bplease\b",
    re.I,
)
_NOT = re.compile(r"^(?:아니\s*(?:근데|그럼|혹시)?\s*(?:대박|미쳤|진짜\s*좋)|아니(?:요|에요|야)?[.!~]*$|no[.!]*$|no,? (?:it'?s|that'?s) (?:fine|ok|okay|good|great))", re.I)


def _words(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}|[가-힣]{2}", s.lower()))


def correction_score(said: str, asked: str = "", interrupted: bool = False) -> int:
    """>= 3 reads as 'you misread me'. Text match only: a model and then the user decide what it means."""
    if not 4 <= len(said) <= SAID_MAX or _NOT.search(said):
        return 0
    s = 3 * bool(_STRONG.search(said)) + min(2, len(_WEAK.findall(said))) + 3 * interrupted
    a, b = _words(asked), _words(said)
    if len(a) >= 3 and len(b) >= 3 and len(a & b) / min(len(a), len(b)) >= 0.6:
        s += 2  # had to ask nearly the same thing again
    if s >= 3:
        s += 2 * bool(_GENERAL.search(said)) - (len(said) > 250)
    return s


def moments_of(turns, session: str = "") -> list[dict]:
    out, asked, answer, interrupted = [], "", "", False
    for role, text, day in turns:
        if role == "assistant":
            answer = text
            continue
        if text == INTERRUPT:
            interrupted = True
            continue
        if asked and (answer or interrupted):
            score = correction_score(text, asked, interrupted)
            if score >= 3:
                out.append({"day": day, "asked": redact(asked[:1500]), "answer": redact(answer)[-400:], "said": redact(text), "score": score, "session": session})
        # a short correction is not a question of its own: keep the original request for the next one
        if not (out and out[-1]["said"] == redact(text) and len(text) < 120):
            asked = text
        answer, interrupted = "", False
    return out


def choose(found: list[dict], limit: int = MAX_MOMENTS) -> list[dict]:
    """Strongest first, at most a few per conversation, no duplicates."""
    out, per, seen = [], {}, set()
    for m in sorted(found, key=lambda m: (m["score"], m["day"]), reverse=True):
        key = re.sub(r"\W+", "", m["said"].lower())[:60]
        if key in seen or per.get(m["session"], 0) >= MAX_PER_SESSION:
            continue
        seen.add(key)
        per[m["session"]] = per.get(m["session"], 0) + 1
        out.append(m)
        if len(out) >= limit:
            break
    return out


def scan() -> tuple[list[dict], int]:
    """(chosen moments, conversations opened). Newest first, stops at the caps above."""
    t0, size, found, n = time.time(), 0, [], 0
    for p in history_files():
        if n >= MAX_FILES or size > MAX_BYTES or time.time() - t0 > MAX_SECONDS:
            break
        try:
            size += p.stat().st_size
            turns = read_code_file(p)
        except OSError:
            continue
        if sum(role == "user" for role, _, _ in turns) >= 2:  # one-shot automation has nobody to correct it
            found += moments_of(turns, p.stem)
            n += 1
    return choose(found), n


def scan_export(path: str) -> tuple[list[dict], int]:
    convs = read_export(path)
    convs.sort(key=lambda t: t[-1][2], reverse=True)
    found = []
    for i, turns in enumerate(convs[:MAX_FILES * 5]):  # exports are text only, so more of them fit
        found += moments_of(turns, f"export-{i}")
    return choose(found), min(len(convs), MAX_FILES * 5)
