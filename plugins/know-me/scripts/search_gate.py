#!/usr/bin/env python3
"""Stop hook: if the question needs outside facts but this turn never opened a source, send the answer back once.
Rules can be skipped by a model; a hook cannot. At most once per turn (stop_hook_active passes), no model call."""
import json, re, sys

NEED = re.compile(
    r"찾아|검색|조사해|알아봐|최신|어떤 내용|무슨 책|얼마|가격|요금|언제|마감|일정|신청|접수|모집|자격증|사례|논문|https?://"
    r"|아이디어.{0,15}(확장|발전)"
    r"|\b(?:look ?up|search for|find out|latest|newest|price|pricing|how much|deadline|release date|when (?:is|does|did)|recommend|is there (?:a|an|any)|any (?:tools?|alternatives?)|research)\b",
    re.I,
)
# questions about the user's own files, code or this tool are not "outside facts"
LOCAL = re.compile(
    r"이 ?폴더|이 ?세션|이 ?(?:저장소|레포|코드|파일)|내 ?(?:코드|파일|레포)|\bme/|\.md\b|\.py\b|\.json\b|know-me"
    r"|\b(?:this|my) (?:repo|repository|folder|file|files|project|session|code|codebase)\b",
    re.I,
)
READ = re.compile(r"webfetch|scrape|get_page_text|read_page|read_paper|web-fetch|alexandria_library_read|deep-research")
SEARCH = re.compile(r"websearch|firecrawl.*search|search_papers")


def turn(path):
    """Last user message and, after it, (searches, opened sources)."""
    q, s, r, pend = "", 0, 0, set()
    with open(path, encoding="utf-8") as f:
        for l in f:
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if d.get("isSidechain"):
                continue
            c = (d.get("message") or {}).get("content")
            if d.get("type") == "user" and not d.get("isMeta"):
                t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
                t = re.sub(r"<system-reminder>.*?</system-reminder>", "", t, flags=re.S).strip()
                if t:
                    q, s, r, pend = t, 0, 0, set()
                for x in c if isinstance(c, list) else []:  # blocked or failed reads do not count
                    if isinstance(x, dict) and x.get("type") == "tool_result" and x.get("tool_use_id") in pend:
                        r += not x.get("is_error")
            elif d.get("type") == "assistant":
                for x in c or []:
                    if isinstance(x, dict) and x.get("type") == "tool_use":
                        n = x["name"].lower()
                        if n in ("agent", "task", "skill"):
                            n += json.dumps(x.get("input", {})).lower()[:2000]
                        if READ.search(n):
                            pend.add(x["id"])
                        s += bool(SEARCH.search(n))
    return q, s, r


def needs(q):
    if len(q) > 500 or re.match(r"<|\d번|[A-Ca-c][.)]\s", q):
        return False  # long thinking-out-loud or an interview answer is a discussion, not a lookup
    return bool(NEED.search(q)) and not LOCAL.search(q)


MSG_KO = ("이번 턴: 검색 {s}회, 원문 읽기 0회. 바깥 사실이 필요한 질문이면 지금 검색하고 핵심 페이지를 최소 2개 열어 읽은 뒤(공식·1차 자료 우선, 검색 도구가 안 보이면 도구 검색으로 불러온다) 답을 처음부터 다시 쓴다. "
          "찾은 것과 달라진 점을 반영하고, 연 페이지만 링크로 단다. 이 훅이 있었다는 말은 하지 않는다. "
          "바깥 사실과 무관한 질문(생각 토론, 짧은 확인, 내 파일 얘기)일 때만 그대로 끝낸다.")
MSG_EN = ("This turn: {s} searches, 0 sources opened. If the question needs outside facts, search now and open at least 2 key pages (official or primary first; if no search tool is visible, find one via tool search), then rewrite the answer from scratch. "
          "Reflect what you found and what changed, and link only pages you opened. Do not mention this hook. "
          "Only if the question is unrelated to outside facts (a discussion, a quick check, the user's own files) may you finish as is.")

if __name__ == "__main__":
    try:
        d = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    if d.get("stop_hook_active"):
        sys.exit(0)
    try:
        q, s, r = turn(d["transcript_path"])
    except (OSError, KeyError):
        sys.exit(0)
    if needs(q) and not r:
        msg = (MSG_KO if re.search(r"[가-힣]", q) else MSG_EN).format(s=s)
        print(json.dumps({"decision": "block", "reason": msg}, ensure_ascii=False))
