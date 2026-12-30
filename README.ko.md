# know-me (나를 아는 AI)

[English](README.md)

Claude가 **내 의도**를 읽고, 쓸수록 덜 틀리게 만드는 Claude Code 플러그인입니다. 항상 켜져 있는 일하는 규칙, 질문마다 나에 관한 명제 중 관련된 것만 꺼내 붙이는 훅, 인터뷰하고 초상을 고치는 스킬로 이뤄져 있습니다. 마크다운과 작은 파이썬 스크립트 2개뿐이고 서버·DB·패키지 설치가 없습니다. **내 Claude 구독**으로 돌아갑니다.

저장 없이 생각·글쓰기 스킬만 쓰고 싶다면 같은 저장소의 [second-angle](plugins/second-angle/README.md)를 보세요.

## 설치 (2줄)

필요한 것: [Claude Code](https://claude.com/claude-code) 2.1.275 이상(CLI 또는 데스크톱), `python3`.

```
/plugin marketplace add aidenselfin/know-me-starter
/plugin install know-me@know-me-starter
```

그다음엔 그냥 Claude에게 말을 걸면 됩니다. 첫 메시지부터 기본값이 적용되고, 첫 세션에 Claude가 **3문항·2분짜리 빠른 시작**(`/know-me:model-me`)을 권합니다. 기본값이 *내* 규칙으로 바뀌는 과정입니다. 싫다고 하면 몇 세션 뒤엔 더 묻지 않고, 인터뷰는 언제든 멈출 수 있습니다.

## 내 데이터는 어디에

처음 쓸 때 **`~/.claude/know-me/`** 에 만들어집니다(`me/` 규칙·명제, `data/` 기록, `learning/` 노트). 첫 메시지의 언어(한국어/영어)에 맞춰 시작됩니다. 플러그인 폴더 밖이라 **업데이트해도 덮이지 않고**, 플러그인을 지워도 남습니다. 고치지 않은 규칙 파일은 업데이트 때 최신 기본값으로 바뀌고, 고친 파일은 건드리지 않습니다. 위치는 환경변수 `KNOW_ME_HOME`으로 바꿉니다. 고치지 않은 파일의 언어 바꾸기: `python3 <플러그인>/scripts/recall.py --lang ko`.

## 왜 "똑똑한 기본값"인가

빈 "나에 대해" 템플릿은 뭘 적어야 할지 알기 전에 규칙부터 쓰라고 하니 계속 비어 있게 됩니다. 남의 프로필을 베끼면 어디가 틀렸는지 보이지 않습니다. 이 플러그인은 그 사이입니다.

- **일하는 규칙:** 바뀔 수 있는 사실은 검색 먼저, 확인한 뒤에 "됐다", 정할 수 있는 건 묻지 않기, 아부 금지.
- **시작 명제 15개:** 확신 `0.6`, 태그 `#default`. 가설로 취급될 만큼 낮고, 첫날부터 쓸 만합니다.
- **한국어 의도 사전:** "~있어?"는 목록, "~해줘"는 바로 실행.

모든 기본값은 덮어쓸 수 있습니다. 확인되면 0.9까지 올라가고 태그가 빠지며, 틀리면 다시 쓰거나 지웁니다.

## 루프

```
질문 → 훅이 관련 명제를 붙임 → 답
                                  ↓ 틀렸다? "그 뜻이 아니야"
   /know-me:tune-me가 규칙을 고침  ←  misreads.md에 한 줄
```

모순되는 규칙은 확신만 깎지 않고 **조건을 붙여 다시 씁니다**("A일 땐 X, B일 땐 Y"). 옛 문장은 남깁니다.

| 훅 | 하는 일 |
|---|---|
| `SessionStart` | 늘 켜 두는 4개 파일(`purpose`·`reading`·`core`·`intent-dictionary`)을 세션마다 한 번, `/compact` 뒤에도 다시 싣습니다. |
| `UserPromptSubmit` | 처음엔 `~/.claude/know-me/`를 만들고, 매 질문마다 관련 명제·반복 실패 한 줄 주의·오늘 상황(`now.md`)을 붙입니다. |
| `Stop` | 바깥 사실이 필요한 질문인데 이번 턴에 원문을 하나도 안 열었으면, 한 번 되돌려 검색하고 읽게 합니다. |

| 스킬 | 쓰는 때 |
|---|---|
| `/know-me:model-me` | 인터뷰로 내 판단 방식을 알려 줄 때(3문항 빠른 시작부터) |
| `/know-me:tune-me` | 교정·새 데이터를 반영할 때 |
| `/know-me:interview-me` | 뭔가 만들기 전에 원하는 걸 정확히 할 때 |
| `/know-me:aha` | 내가 서 있지 않은 자리의 각도(전제 뒤집기·인센티브·이미 있는 것)가 필요할 때 |
| `/know-me:co-write` | 긴 글을 내 말투로, 겪지 않은 경험을 지어내지 않고 쓸 때 |
| `/know-me:reader-check` | 초안을 독자 입장에서 읽고 이탈·막힘을 덜어낼 때 |
| `/know-me:study` | 답을 받는 대신 직접 이해하며 공부할 때 |

## 예전(폴더 클론) 방식에서 옮기기

예전 `me/`를 `~/.claude/know-me/me/`로 복사하고(내 파일이 기본값보다 우선), 클론의 `CLAUDE.md`·`.claude/settings.json`을 지운 뒤 플러그인을 설치합니다. 예전 프로젝트 훅이 있으면 플러그인이 조용히 빠져서 중복으로 실리지 않습니다.

## 다른 에이전트

플러그인은 Claude Code 기능입니다. 다른 곳에서는 `~/.claude/know-me/me/*.md`를 지침으로 읽히고 답하기 전에 `python3 plugins/know-me/scripts/recall.py "<메시지>"`를 돌리면 됩니다([AGENTS.md](AGENTS.md)).

## 개인정보

- 초상은 내 컴퓨터의 평문 파일입니다. 스크립트는 네트워크 호출이 없고, Claude가 읽은 내용은 다른 프롬프트처럼 모델 제공사로 갑니다.
- `~/.claude/know-me/`는 git 저장소가 아닙니다. 공개 저장소에 올리지 마세요.
- 비밀번호·키·식별번호·타인 실명·건강/금융 세부는 적지 마세요.
- 플러그인 훅은 내 사용자 권한으로 실행됩니다. 설치 전에 `plugins/know-me/hooks/hooks.json`과 `scripts/`를 읽어 보세요. 짧습니다.

## 개발·시험

```bash
claude plugin validate .                              # 마켓플레이스
claude plugin validate plugins/know-me                # 플러그인
python3 plugins/know-me/scripts/recall.py --test      # 훅 자체 시험
claude --plugin-dir plugins/know-me                   # 설치 없이 써 보기
```

## 어디서 나왔나

김주현([aidenselfin](https://github.com/aidenselfin))이 만들었습니다. 2026년 11월부터 매일 쓰면서 되는 것과 안 되는 것을 [블로그](https://velog.io/@aidenselfin)에 적고 있습니다.

한 줄로 줄이면 이렇습니다. **AI가 나를 잘못 읽을 때마다 시험 문제로 남기고, 시험 점수가 오를 때만 규칙을 더한다.**

제 설정으로 그 시험을 돌린 결과입니다(2026-12-27).

| 문항 | 세부 규칙 (11KB) | 목표 4개 (2.7KB) | 지침 없음 |
|---|---|---|---|
| 규칙이 이미 보고 고친 지난 오독 30건 | 0.74 | 0.71 | 0.33 |
| 처음 보는 오독 14건 | 0.64 | 0.75 | 0.46 |
| 구체적인 지시 8건 | 0.88 | 0.96 | 0.84 |

나를 알려 주는 것은 효과가 컸고, 세부 규칙을 쌓는 것은 그렇지 않았습니다. 한 사람의 자료를 모델이 한 번 채점한 결과이고, 앞 두 열의 차이는 오차 범위 안입니다. 시험 실행기는 아직 이 저장소에 없습니다.

이걸 바탕으로 무언가 만드신다면 링크를 남겨 주시면 고맙겠습니다.

## 출처

- `interview-me` 스킬: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)(MIT), 수정 없음.
- `model-me`의 바탕: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), 결정적 사건 면접법(Klein 외)과 레퍼토리 그리드(Kelly).
- `aha`: Deng·Brucks·Toubia 2026([arXiv 2602.20408](https://arxiv.org/abs/2602.20408)), 아이디어 다양성에 페르소나와 단계별 사고를 같이 쓰는 방법.
- 확신도 있는 명제: GUM(General User Models) 연구에서 착안했습니다.

## 라이선스

[MIT](LICENSE). 끄려면 `/plugin uninstall know-me@know-me-starter`.
