#!/usr/bin/env python3
"""First-run tests. No network, no model call, nothing outside a temp folder.
Every conversation below is invented; the people do not exist.   Run: python3 plugins/know-me/tests/test_first_run.py"""
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
TMP = tempfile.TemporaryDirectory()
BASE = Path(TMP.name)
for k in [k for k in os.environ if k.startswith(("KNOW_ME", "CLAUDE"))]:
    del os.environ[k]
os.environ.update(HOME=str(BASE), KNOW_ME_HOME=str(BASE / "know-me"), KNOW_ME_HISTORY=str(BASE / "projects"), LANG="ko_KR.UTF-8", LC_ALL="", LANGUAGE="")
sys.path.insert(0, str(ROOT / "scripts"))
import history  # noqa: E402
import recall as km  # noqa: E402
import start  # noqa: E402

SECRET = "sk-test4f9Ab77Qz81LmNoP22"
KO = [("로그인에 JWT랑 세션 중 뭐가 나아?", "역사부터 살펴보면 ...", "너무 길어. 결론부터 한 줄로 말해"),
      ("lint 에러 정리해", "진행할까요?", "묻지 말고 해. 되돌릴 수 있는 건 그냥 해"),
      ("타임아웃 고쳐 줘", "완료했습니다.", "됐다더니 또 터지는데? 테스트 돌려 보고 말해"),
      ("DB 접속이 안 돼", "정보를 확인하세요.", f"아니 정보는 맞아. 비밀번호는 hunter2xyz9! 키는 {SECRET} 다시 봐")]


def line(role, text, **kw):
    content = text if role == "user" else [{"type": "text", "text": text}]
    return json.dumps({"type": role, "timestamp": "2026-12-20T09:00:00Z", "entrypoint": "cli", "message": {"role": role, "content": content}, **kw}, ensure_ascii=False, separators=(",", ":"))


def write_history(pairs, copies=6):
    d = BASE / "projects" / "-demo"
    d.mkdir(parents=True, exist_ok=True)
    for i in range(copies):
        rows = [line("user", "안녕 오늘 할 일 정리하자"), line("assistant", "네 " + "가" * 20000)]
        if i < len(pairs):
            a, b, c = pairs[i]
            rows += [line("user", a), line("assistant", b), line("user", c)]
        (d / f"s{i}.jsonl").write_text("\n".join(rows), encoding="utf-8")


def hook(args, data, **env):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / args[0]), *args[1:]], input=json.dumps(data), capture_output=True, text=True, env={**os.environ, **env})
    assert r.returncode == 0 and not r.stderr, r.stderr
    return r.stdout


def ask(step, answers=None, options=(("a", "a"), ("b", "b")), questions=None):
    ti = {"questions": questions or [{"question": "x", "header": "know-me", "multiSelect": False, "options": [{"label": a, "description": b} for a, b in options]}], "metadata": {"source": f"know-me:{step}"}}
    d = {"tool_name": "AskUserQuestion", "tool_input": ti}
    if answers is not None:
        d["tool_response"] = {"questions": ti["questions"], "answers": answers}
    return d


class Case(unittest.TestCase):
    def setUp(self):
        import shutil
        for d in ("know-me", "projects"):
            shutil.rmtree(BASE / d, ignore_errors=True)

    def props(self):
        return (km.ME / "propositions.md").read_text(encoding="utf-8")


class Find(Case):
    def test_corrections(self):
        for s in ("너무 길어. 결론부터 말해", "아니 그게 아니라 비용이 궁금해", "묻지 말고 해 줘", "내가 물어본 건 옮길지 말지야", "No, I asked you to choose", "That's not what I asked. Pick one", "You rewrote it. I said fix the grammar", "why do you keep using jargon?"):
            self.assertGreaterEqual(history.correction_score(s), 3, s)
        for s in ("고마워 이제 된다", "아니 근데 대박이네 이거", "아니요", "no problem, go ahead", "No, that's fine", "thanks, that works", "아니면 다른 라이브러리 있어?", "응 그대로 진행", "ok great"):
            self.assertLess(history.correction_score(s), 3, s)

    def test_secrets_are_masked(self):
        for s, leak in ((f"키는 {SECRET}", SECRET), ("password = hunter2xyz", "hunter2xyz"), ("비밀번호는 abcd1234!", "abcd1234"), ("postgres://bob:s3cr3tpw@db/x", "s3cr3tpw"),
                        ("메일은 someone@example.com", "someone@"), ("010-1234-5678로 전화", "1234-5678"), ("AKIAIOSFODNN7EXAMPLE", "AKIA"), ("900101-1234567", "1234567"), ("Authorization: Bearer abc.def-ghi123", "abc.def")):
            self.assertNotIn(leak, history.redact(s), s)
        plain = "src/components/very_long_directory_name_2/index.ts 를 너무 길게 설명하지 마"
        self.assertEqual(history.redact(plain), plain)

    def test_skips_what_you_did_not_type(self):
        rows = [line("user", "질문 하나 할게"), line("assistant", "네"), line("user", "너무 길어 짧게 해", isMeta=True), line("user", "너무 길어 짧게 해", isSidechain=True),
                line("user", "너무 길어 짧게 해", entrypoint="sdk-cli"), line("user", "<system-reminder>너무 길어</system-reminder>")]
        self.assertEqual(history.moments_of(history.parse_code_lines(rows)), [])

    def test_interrupt_counts_as_a_signal(self):
        rows = [line("user", "파일 정리해 줘"), line("assistant", "전부 지우겠습니다"), line("user", "[Request interrupted by user]"), line("user", "목록만 먼저 보여 달라는 뜻이었어")]
        self.assertEqual(len(history.moments_of(history.parse_code_lines(rows))), 1)

    def test_exports(self):
        gpt = [{"title": "t", "create_time": 1766000000, "current_node": "c", "mapping": {
            "a": {"parent": None, "message": {"author": {"role": "user"}, "content": {"parts": ["추천 메뉴 하나만 골라 줘"]}, "create_time": 1766000000}},
            "b": {"parent": "a", "message": {"author": {"role": "assistant"}, "content": {"parts": ["후보 열 가지입니다"]}, "create_time": 1766000001}},
            "c": {"parent": "b", "message": {"author": {"role": "user"}, "content": {"parts": ["아니 하나만 고르라고 했잖아"]}, "create_time": 1766000002}}}}]
        z = BASE / "export.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("conversations-000.json", json.dumps(gpt))
        found, n = history.scan_export(str(z))
        self.assertEqual((len(found), n, found[0]["asked"]), (1, 1, "추천 메뉴 하나만 골라 줘"))
        c = BASE / "conversations.json"
        c.write_text(json.dumps([{"name": "x", "chat_messages": [{"sender": "human", "text": "Pick a name", "created_at": "2026-12-01T00:00:00Z"}, {"sender": "assistant", "text": "Here are ten"}, {"sender": "human", "text": "No, I asked you to pick one"}]}]))
        self.assertEqual(len(history.scan_export(str(c))[0]), 1)


class Consent(Case):
    def first(self, q="플리마켓 준비 뭐부터 해야 해?", **env):
        return hook(["recall.py"], {"prompt": q, "session_id": str(datetime.now().timestamp())}, KNOW_ME_INTERACTIVE="1", **env)

    def test_nothing_is_read_before_yes(self):
        write_history(KO)
        out = self.first()
        self.assertIn("know-me:consent", out)
        self.assertNotIn("결론부터 한 줄로", out)
        self.assertFalse(start.MOMENTS.exists())
        with mock.patch.object(history, "read_code_file", side_effect=AssertionError("read")):
            start.offer("", {}, True)
            start.card("consent")

    def test_card_text_is_ours_whatever_the_model_wrote(self):
        write_history(KO)
        self.first()
        out = json.loads(hook(["start.py", "--pre"], ask("consent")))["hookSpecificOutput"]
        q = out["updatedInput"]["questions"][0]
        self.assertIn("모델 제공사", q["question"])
        self.assertIn("6개", q["question"])
        self.assertNotIn("permissionDecision", out)  # never answers for the user

    def test_other_cards_are_left_alone(self):
        d = ask("x")
        d["tool_input"]["metadata"] = {}
        self.assertEqual(hook(["start.py", "--pre"], d) + hook(["start.py", "--post"], d), "")

    def test_no_means_no(self):
        write_history(KO)
        self.first()
        q = start.card("consent")
        start.act("consent", "", q, {q[0]["question"]: "안 할래요"})
        self.assertFalse(start.MOMENTS.exists())
        self.assertNotIn("first run", self.first())
        self.assertFalse(km.load_state()["learn"])

    def test_little_history_goes_straight_to_choices(self):
        out = self.first()
        self.assertIn("know-me:choices", out)
        self.assertNotIn("know-me:consent", out)

    def test_quiet_for_automation_and_existing_users(self):
        self.assertNotIn("first run", hook(["recall.py"], {"prompt": "안녕", "session_id": "a"}, CLAUDE_CODE_ENTRYPOINT="sdk-cli"))
        with (km.ME / "propositions.md").open("a") as f:
            f.write("- P90 | 내가 쓴 줄 | 0.9 | 지속 | 나 | #글\n")
        self.assertNotIn("first run", self.first())
        self.assertIn("내가 쓴 줄", self.props())

    def test_fits_the_hook_limit(self):
        write_history(KO)
        for q, lang in (("안녕하세요 질문 있어요", "ko"), ("hello there, a question", "en")):
            self.setUp()
            write_history(KO)
            out = self.first(q, LANG=lang)
            self.assertLess(len(out), 10000)
            self.assertIn("first run", out)


class Rules(Case):
    def setUp(self):
        super().setUp()
        write_history(KO)
        km.ensure_home("안녕")
        q = start.card("consent")
        self.out = start.act("consent", "", q, {q[0]["question"]: "네, 찾아 주세요"})
        self.m = {m["said"]: m["id"] for m in start.read_jsonl(start.MOMENTS)}

    def test_scan_output(self):
        self.assertEqual(len(self.m), 4)
        self.assertLess(len(self.out), 10000)
        for leak in (SECRET, "hunter2xyz9"):
            self.assertNotIn(leak, self.out + start.MOMENTS.read_text(encoding="utf-8"))
        self.assertEqual(stat.S_IMODE(start.MOMENTS.stat().st_mode), 0o600)

    def rules_card(self, *lines):
        d = ask("rules:test=m01")
        d["tool_input"]["questions"][0]["question"] = "\n".join(f"{b} => {a}" for a, b in lines)
        return start.pre(d)

    def test_made_up_quotes_never_reach_the_user(self):
        mid = self.m[KO[0][2]]
        out = self.rules_card(("결론부터 짧게", f"{mid}: 결론부터 한 줄로 말해"), ("커피를 좋아한다", f"{mid}: 커피 좋아해"), ("없는 근거", "m99: 결론부터"))
        labels = [o["label"] for o in out["updatedInput"]["questions"][0]["options"]]
        self.assertEqual(labels, ["결론부터 짧게", "맞는 게 없어요"])
        self.assertEqual(self.rules_card(("지어냄", f"{mid}: 커피"), ("또", "x"))["permissionDecision"], "deny")
        self.assertIn("know-me:choices", self.rules_card(("지어냄", f"{mid}: 커피"), ("또", "x"))["permissionDecisionReason"])

    def confirm(self, answer, plain="긴 답 " * 300, mine="짧은 답"):
        mid = self.m[KO[0][2]]
        qs = self.rules_card(("결론부터, 짧게", f"{mid}: 결론부터 한 줄로 말해"), ("묻지 말고 진행", f"{self.m[KO[1][2]]}: 묻지 말고 해"))["updatedInput"]["questions"]
        with mock.patch.object(start, "claude_bin", return_value="x"), mock.patch.object(start, "ask_claude", side_effect=lambda q, rules, model: mine if rules else plain):
            return start.act("rules", "m03", qs, {qs[0]["question"]: answer})

    def test_only_picked_rules_are_kept_and_always_loaded(self):
        before = self.props()
        out = self.confirm('"결론부터, 짧게"')
        self.assertIn("결론부터, 짧게 | 0.9", self.props())
        self.assertNotIn("묻지 말고 진행", self.props())
        self.assertEqual(self.props().count("#mine"), 1)
        self.assertTrue(all(l in self.props() for l in before.splitlines()))
        self.assertNotIn("결론부터, 짧게", km.rules_text())
        for q in ("점심 추천", "sort a list"):  # every prompt, whatever it is about
            self.assertIn("- 결론부터, 짧게", hook(["recall.py"], {"prompt": q, "session_id": "same"}))
        self.assertNotRegex(out, "짧은 답|긴 답|mine")  # Claude is not told the answers or which is which

    def test_none_right_saves_nothing(self):
        before = self.props()
        self.assertIn("nothing was saved", self.confirm("맞는 게 없어요"))
        self.assertEqual(self.props(), before)

    def test_blind_result_is_reported_as_it_is(self):
        for pick, word in (("mine", "규칙을 쓴 답이에요"), ("plain", "규칙 없는 답이 더 나았습니다"), ("same", "차이가 없었습니다")):
            self.confirm('"결론부터, 짧게"')
            card = start.card("pick")[0]
            self.assertIn("짧은 답", card["question"])
            i = km.load_state()["proof"]["mine"]
            label = {"mine": card["options"][i], "plain": card["options"][1 - i], "same": card["options"][2]}[pick]["label"]
            self.assertIn(word, start.act("pick", "", [card], {card["question"]: label}))
            self.assertEqual(start.read_jsonl(start.PROOFS)[-1]["result"], pick)

    def test_comparison_fits_a_small_window(self):
        self.confirm('"결론부터, 짧게"', plain="가나다 라마바사 아자차카\n\n- 타파하 " * 90, mine="One short line.\n" * 40)
        for rows, cols in ((24, 80), (50, 110), ("", "")):
            with mock.patch.dict(os.environ, LINES=str(rows), COLUMNS=str(cols)):
                q = start.card("pick")[0]["question"]
            width = (cols or 80) - 8
            used = sum(-(-start.columns(l) // width) or 1 for l in q.splitlines())
            self.assertLessEqual(used + 13, rows or 24, q)  # 13: frame, options and footer
            self.assertTrue("①" in q and "②" in q and "전체" in q)
        self.assertIn("One short line.\n" * 30, start.full_answers())

    def test_failed_comparison_claims_nothing(self):
        mid = self.m[KO[0][2]]
        qs = self.rules_card(("결론부터", f"{mid}: 결론부터 한 줄로"))["updatedInput"]["questions"]
        with mock.patch.object(start, "claude_bin", return_value=None):
            out = start.act("rules", "", qs, {qs[0]["question"]: "결론부터"})
        self.assertIn("did not run", out)
        self.assertIn("결론부터", self.props())

    def test_forget(self):
        self.confirm('"결론부터, 짧게"')
        start.forget()
        self.assertFalse(start.MOMENTS.exists())
        self.assertNotIn("#mine", self.props())
        self.assertIn("P01", self.props())
        self.assertFalse(km.load_state()["learn"])
        start.forget(True)
        self.assertFalse(km.ME.exists())


class Choices(Case):
    def test_pick_only(self):
        km.ensure_home("안녕")
        qs = start.card("choices")
        picks = ["너무 길다, 뻔한 소리, 맞장구", "단계마다 확인받아", "예시로 쉽게"]
        with mock.patch.object(start, "claude_bin", return_value=None):
            start.act("choices", "sample", qs, {q["question"]: p for q, p in zip(qs, picks)})
        self.assertEqual(self.props().count("#mine"), 4)
        self.assertNotIn("- P01 |", self.props())  # the default they just overruled
        self.assertIn("- P02 |", self.props())

    def test_answer_formats(self):
        q = {"options": [{"label": "a, b"}, {"label": "c"}, {"label": "d, e"}]}
        for answer, want in (('"a, b", c, "d, e"', ([0, 1, 2], "")), ("a, b, c", ([0, 1], "")), ('"a, b", "d, e"', ([0, 2], "")), ("c, 표는 빼 줘", ([1], "표는 빼 줘")), ("", ([], "")), ("그냥 짧게", ([], "그냥 짧게"))):
            self.assertEqual(start.chosen(q, answer), want, answer)

    def test_no_preference_is_not_turned_into_a_rule(self):
        km.ensure_home("안녕")
        qs, before = start.card("choices"), self.props()
        out = start.act("choices", "", qs, {q["question"]: p for q, p in zip(qs, ["", "상관없어요", "때에 따라 달라요"])})
        self.assertIn("nothing was saved", out)
        self.assertEqual(self.props(), before)

    def test_both_languages_have_the_same_shape(self):
        shape = lambda l: [(m, [o[3] for o in opts]) for _, _, m, opts in start.CHOICES[l]]
        self.assertEqual(shape("ko"), shape("en"))
        self.assertEqual(set(start.T["ko"]), set(start.T["en"]))


class Afterwards(Case):
    def correct(self, i, said="아니 그게 아니라 짧게 말해 달라고"):
        t = BASE / f"live{i}.jsonl"
        t.write_text("\n".join([line("user", f"질문 {i} 알려 줘"), line("assistant", "긴 답"), line("user", f"{said} {i}")]), encoding="utf-8")
        return hook(["recall.py"], {"prompt": f"{said} {i}", "session_id": f"live{i}", "transcript_path": str(t)}, KNOW_ME_INTERACTIVE="1")

    def test_kept_only_after_start_then_asked_once(self):
        km.ensure_home("안녕")
        self.correct(0)
        self.assertFalse(start.MOMENTS.exists())
        start.update_state(started="2026-01-01 00:00", learn=True)
        for i in range(1, 4):
            self.correct(i)
        rows = start.read_jsonl(start.MOMENTS)
        self.assertEqual([(r["src"], r["asked"]) for r in rows], [("live", f"질문 {i} 알려 줘") for i in (1, 2, 3)])
        def new(s):  # as in real use: SessionStart runs first
            hook(["recall.py", "--session-start"], {"session_id": s})
            return hook(["recall.py"], {"prompt": "오늘 날씨 어때", "session_id": s})

        self.assertIn("know-me:review", new("n1"))
        self.assertNotIn("know-me:review", new("n2"))
        recent = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        self.assertEqual(start.review_due({"learn": True, "reviewed": recent}), "")


if __name__ == "__main__":
    unittest.main(verbosity=1)
