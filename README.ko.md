# know-me-starter

[English](README.md)

AI 코딩 에이전트가 **내 의도**를 읽고, 쓸수록 덜 틀리게 만드는 파일 기반 하네스입니다. 마크다운과 파이썬 스크립트 2개뿐입니다. 서버·DB·패키지 설치가 없습니다.

## 3분 시작

필요한 것: [Claude Code](https://claude.com/claude-code)(CLI 또는 데스크톱), `python3`.

1. 이 폴더를 받아(clone 또는 다운로드) **폴더 안에서** Claude Code를 엽니다. 훅 승인을 물으면 허용합니다.
2. 그냥 아무거나 물어봅니다. 기본값이 바로 적용됩니다.
3. 10~30분 여유가 있을 때 `/model-me`를 입력합니다. 한 번에 하나씩 인터뷰해 기본값을 **내** 규칙으로 바꿉니다. 언제든 멈춰도 됩니다.

훅 확인: `python3 tools/recall.py "같은 버그가 또 나왔어"`

## 왜 "똑똑한 기본값"인가

빈 "나에 대해" 템플릿은 뭘 적어야 할지 알기 전에 규칙부터 쓰라고 하니 계속 비어 있게 됩니다. 남의 프로필을 베끼면 어디가 틀렸는지 보이지 않습니다. 이 스타터는 그 사이입니다.

- **일하는 규칙:** 바뀔 수 있는 사실은 검색 먼저, 확인한 뒤에 "됐다", 정할 수 있는 건 묻지 않기, 아부 금지.
- **시작 명제 15개:** 확신 `0.6`, 태그 `#default`. 가설로 취급될 만큼 낮고, 첫날부터 쓸 만합니다.
- **한국어 의도 사전:** "~있어?"는 목록, "~해줘"는 바로 실행.

모든 기본값은 덮어쓸 수 있습니다. 확인되면 0.9까지 올라가고 태그가 빠지며, 틀리면 다시 쓰거나 지웁니다.

## 루프

```
질문 → 훅이 관련 명제를 붙임 → 답
                              ↓ 틀리면 "그게 아니라"
   /tune-me가 규칙을 고쳐 씀  ←  me/misreads.md에 한 줄
```

반대 증거가 오면 확신만 깎지 않고 **조건을 붙여**("X일 땐 A, Y일 땐 B") 다시 쓰고 옛 문장을 남깁니다.

| 경로 | 역할 |
|---|---|
| `CLAUDE.md` / `AGENTS.md` | 진입점 (Claude Code / 다른 에이전트) |
| `me/purpose.md`, `reading.md`, `core.md` | 늘 로드: 목적, 일하는 법, 핵심 판단 |
| `me/intent-dictionary.md` | 늘 로드: 표현 → 원하는 답의 모양 |
| `me/propositions.md` | 나에 대한 명제. 관련된 줄만 로드 |
| `me/memory.md`, `me/now.md` | 사실(필요할 때), 오늘 상황(24시간 자동 첨부) |
| `me/misreads.md` | 잘못 읽은 기록 |
| `tools/recall.py` | 프롬프트 훅 (`--test`로 자체 점검) |
| `tools/collect.py` | 선택: 내가 예전에 쓴 말을 모아 `/tune-me`에 넣기 |

| 스킬 | 용도 |
|---|---|
| `/model-me` | 인터뷰로 내 판단 방식 꺼내기 |
| `/tune-me` | 교정·새 데이터 반영 |
| `/interview-me` | 만들기 전에 진짜 원하는 것 확정 (영문 지침) |
| `/study` | 해설지 대신 직접 이해하며 배우기 |

## 한국어 / 영어

기본은 한국어입니다. `en/me/`에 `me/` 전체의 영어판이 있습니다.

```bash
cp -r en/me/* me/     # 영어로 전환 (me/를 덮어쓰므로 내 내용이 쌓이기 전에)
git checkout -- me/   # 처음 상태의 한국어판으로 복원 (내 수정 내용은 사라짐)
```

## 다른 에이전트

`AGENTS.md`를 읽게 하면 됩니다. 자동 훅과 슬래시 명령은 Claude Code 기능이라, 다른 에이전트는 안내대로 `recall.py`를 실행하고 스킬 파일을 읽습니다.

## 모든 프로젝트에 적용 (선택)

`~/.claude/CLAUDE.md`에 추가합니다(경로는 맞게 수정).

```markdown
@~/know-me-starter/me/purpose.md
@~/know-me-starter/me/reading.md
@~/know-me-starter/me/core.md
@~/know-me-starter/me/intent-dictionary.md
위 파일들의 `me/`, `tools/`는 ~/know-me-starter 안의 폴더를 뜻한다.
```

`.claude/settings.json`의 `UserPromptSubmit` 훅을 `~/.claude/settings.json`에 넣되 `$CLAUDE_PROJECT_DIR`를 절대 경로로 바꾸고, `.claude/skills/*`를 `~/.claude/skills/`에 복사하거나 심볼릭 링크합니다.

## 개인정보

- 프로필은 이 폴더의 텍스트 파일입니다. 스크립트는 네트워크를 쓰지 않습니다. 다만 에이전트가 읽은 내용은 다른 프롬프트처럼 모델 제공사로 전송됩니다.
- **`me/`는 git이 추적합니다.** 내 정보가 쌓인 뒤에는 공개 저장소에 올리지 마세요. 원격을 지우거나(`git remote remove origin`) 비공개 저장소를 쓰세요.
- `data/`, `learning/`, `me/archive/`는 git에서 제외됩니다.
- 비밀번호·키·식별번호·타인 실명·건강/금융 세부는 저장하지 마세요.

## 출처

- `interview-me` 스킬: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT), 수정 없음.
- `model-me`의 발상: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), [personal-context-portfolio](https://github.com/nlwhittemore/personal-context-portfolio), Critical Decision Method(Klein 외), Repertory Grid(Kelly).
- 확신도 붙은 명제: GUM(General User Models) 연구의 발상.

## 라이선스

[MIT](LICENSE). 끄려면 `CLAUDE.md`와 `.claude/settings.json`을 지웁니다.
