# know-me (나를 아는 AI)

[English](README.md)

Claude가 **내 의도**를 읽고, 쓸수록 덜 틀리게 만드는 Claude Code 플러그인입니다. 지난 대화에서 내가 고쳐 말한 순간을 찾아 규칙 후보로 보여 주고, 나는 맞는 것만 고릅니다. 항상 켜져 있는 일하는 규칙, 질문마다 관련된 명제만 꺼내 붙이는 훅, 더 깊게 인터뷰하고 고치는 스킬이 함께 들어 있습니다. 마크다운과 작은 파이썬 스크립트뿐이고 서버·DB·패키지 설치가 없습니다. **내 Claude 구독**으로 돌아갑니다.

저장 없이 생각·글쓰기 스킬만 쓰고 싶다면 같은 저장소의 [second-angle](plugins/second-angle/README.md)를 보세요.

## 설치 (한 줄)

필요한 것: [Claude Code](https://claude.com/claude-code) 2.1.275 이상, `python3`. 터미널에 붙여 넣으면 설치되고 바로 시작합니다.

```
claude plugin marketplace add aidenselfin/know-me-starter && claude plugin install know-me@know-me-starter && claude "/know-me:start"
```

이미 열린 Claude Code 안에서라면 `/plugin marketplace add aidenselfin/know-me-starter`, `/plugin install know-me@know-me-starter`, (필요하다고 나오면 `/reload-plugins`) 다음에 평소처럼 말을 걸면 됩니다. 첫 답 끝에 시작 카드가 한 번 뜹니다.

## 처음 1분

쓸 것은 없고 고르기만 합니다.

1. **동의.** 지난 Claude Code 대화에서 "그게 아니라" 하고 고쳐 말한 순간을 찾아도 되는지 묻습니다. 그 전에는 대화 파일의 개수와 크기만 봅니다. 대화가 적거나 읽히기 싫으면 객관식 3개로 대신합니다.
2. **고르기.** 찾은 규칙 후보를 최대 3개, 내가 실제로 한 말과 함께 보여 줍니다. 맞는 것만 고릅니다. 인용이 기록과 다르면 화면에 나오기 전에 버려지고, 안 고른 것은 저장하지 않습니다.
3. **가려 놓고 비교.** 예전에 했던 질문 하나에 대한 답 두 개를 보여 줍니다. 하나만 내 규칙을 썼고, 고른 뒤에 어느 쪽인지 알려 줍니다. 규칙 없는 답을 골랐다면 "효과가 없었다"고 나옵니다.

그 뒤에는 평소처럼 쓰면 됩니다. 고쳐 말하면 그 순간이 내 컴퓨터에 쌓이고, 3번쯤 모이면(최소 3일 간격) 한 번만 확인을 받습니다. 확인한 규칙은 매 질문에 함께 실립니다.

- **ChatGPT를 주로 썼다면:** 먼저 객관식으로 시작하세요. 내보내기(설정 → 데이터 제어)는 [도착까지 최대 7일](https://help.openai.com/en/articles/7260999-how-do-i-export-my-chatgpt-data)이 걸립니다. 파일이 오면 "ChatGPT 기록 가져와"라고 하고 zip 경로를 알려 주면 됩니다. claude.ai 내보내기도 됩니다.
- **지우기:** "know-me 다 지워 줘". 다시 시작하기는 `/know-me:start`.

## 내 데이터는 어디에

처음 쓸 때 **`~/.claude/know-me/`** 에 만들어집니다(`me/` 규칙·명제, `data/` 고쳐 말한 순간의 발췌와 비교 결과, `learning/` 노트). 첫 메시지의 언어(한국어/영어)에 맞춰 시작됩니다. 플러그인 폴더 밖이라 **업데이트해도 덮이지 않고**, 플러그인을 지워도 남습니다. 고치지 않은 규칙 파일은 업데이트 때 최신 기본값으로 바뀌고, 고친 파일은 건드리지 않습니다. 위치는 환경변수 `KNOW_ME_HOME`으로 바꿉니다. 고치지 않은 파일의 언어 바꾸기: `python3 <플러그인>/scripts/recall.py --lang ko`.

## 왜 "똑똑한 기본값"인가

빈 "나에 대해" 템플릿은 뭘 적어야 할지 알기 전에 규칙부터 쓰라고 하니 계속 비어 있게 됩니다. 남의 프로필을 베끼면 어디가 틀렸는지 보이지 않습니다. 이 플러그인은 그 사이입니다.

- **일하는 규칙:** 바뀔 수 있는 사실은 검색 먼저, 확인한 뒤에 "됐다", 정할 수 있는 건 묻지 않기, 아부 금지.
- **시작 명제 15개:** 확신 `0.6`, 태그 `#default`. 가설로 취급될 만큼 낮고, 첫날부터 쓸 만합니다.
- **한국어 의도 사전:** "~있어?"는 목록, "~해줘"는 바로 실행.

모든 기본값은 덮어쓸 수 있습니다. 시작할 때 직접 고른 규칙은 `0.9`에 `#mine #always` 태그로 저장되고 기본값보다 우선합니다. 나머지 기본값은 확인되면 0.9까지 올라가고 태그가 빠지며, 틀리면 다시 쓰거나 지웁니다.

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
| `UserPromptSubmit` | 처음엔 `~/.claude/know-me/`를 만들고, 매 질문마다 내가 확인한 규칙·관련 명제·반복 실패 한 줄 주의·오늘 상황(`now.md`)을 붙입니다. 시작한 뒤에는 고쳐 말한 메시지를 직전 질문·답 끝부분과 함께 `data/`에 남깁니다. |
| `PreToolUse`·`PostToolUse` (`AskUserQuestion`) | know-me 카드에만 작동합니다. 문구를 정해진 원문으로 채우고, 인용이 진짜인지 확인하고, 실제로 누른 답을 저장합니다. 동의와 확인을 모델이 대신할 수 없게 하려는 것입니다. |
| `Stop` | 바깥 사실이 필요한 질문인데 이번 턴에 원문을 하나도 안 열었으면, 한 번 되돌려 검색하고 읽게 합니다. |

| 스킬 | 쓰는 때 |
|---|---|
| `/know-me:start` | 처음 시작, 다시 시작, ChatGPT 기록 가져오기, 지우기 |
| `/know-me:model-me` | 더 긴 인터뷰로 내 판단 방식을 알려 줄 때 |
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

- 초상은 내 컴퓨터의 평문 파일입니다. 스크립트는 네트워크를 직접 쓰지 않습니다. 다만 비교용 답 2개는 내 `claude` 명령을 불러 만들고, Claude가 읽은 내용은 다른 프롬프트처럼 모델 제공사로 갑니다.
- **지난 대화는 동의한 뒤에만 읽습니다.** 최근 대화 200개까지를 내 컴퓨터에서 글자 일치로 훑고(모델 호출 없음, 12초 상한), 발췌 최대 16개(많아야 7천 토큰)만 모델에 보냅니다.
- 비밀번호·키·이메일·전화번호처럼 보이는 것은 저장하거나 보내기 전에 가립니다. 글자 모양으로 찾는 것이라 놓칠 수 있습니다.
- "know-me 다 지워 줘" 또는 `python3 <플러그인>/scripts/start.py forget`: 발췌·비교 결과·확인한 규칙을 지우고 수집을 멈춥니다. `forget --all`은 프로필 전체를 지웁니다.
- `~/.claude/know-me/`는 git 저장소가 아닙니다. 공개 저장소에 올리지 마세요.
- 비밀번호·키·식별번호·타인 실명·건강/금융 세부는 적지 마세요.
- 플러그인 훅은 내 사용자 권한으로 실행됩니다. 설치 전에 `plugins/know-me/hooks/hooks.json`과 `scripts/`를 읽어 보세요. 짧습니다.

## 개발·시험

```bash
claude plugin validate .                              # 마켓플레이스
claude plugin validate plugins/know-me                # 플러그인
python3 plugins/know-me/scripts/recall.py --test      # 훅 자체 시험
python3 plugins/know-me/tests/test_first_run.py       # 첫 사용 흐름 시험(지어낸 대화, 모델 호출 없음)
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

## 첫 사용을 얼마나 줄였나

0.2.2(인터뷰 3문항)와 0.3.0(고르기)을 같은 조건에서 3번씩 돌렸습니다(Claude Code 2.1.351, Sonnet 5.5, 2027-01-01, 가운데 값). **세 사람은 모두 지어낸 인물이고, 과거 대화도 지어냈고, 답도 모델이 대신했습니다.**

| | 기록 많은 개발자 | 기록 거의 없는 기획자 | 영어 쓰는 PM |
|---|---|---|---|
| 끝까지 걸린 기계 시간 | 44초 → 31초 | 56초 → 33초 | 25초 → 25초 |
| 직접 쓴 글자 | 205 → 0 | 192 → 0 | 195 → 0 |
| 누른 횟수(카드 선택 + 권한 승인, 화살표 이동 제외) | 7 → 6 | 4 → 5 | 2 → 6 |
| 쌓인 규칙 | 3 → 3 | 3 → 3 | 1 → 3 |

- 규칙에 본인 말 인용이 붙은 것: 1/20 → 27/27, 27개 모두 기록과 일치. 본인이 하지 않은 말을 단정한 것: 1/20 → 0/27.
- 시간에는 사람이 읽고 생각하는 시간이 빠져 있습니다. 새 흐름의 시간에는 이전에 없던 비교용 답 2개를 만드는 시간이 들어 있습니다. 영어 PM의 이전 흐름 3번 중 2번은 질문 하나 만에 끝난 것으로 기록돼 이전 쪽에 유리합니다.
- 가려 놓은 비교 9번에서 모두 규칙을 쓴 답이 뽑혔습니다. 고른 쪽이 그 규칙을 바라도록 정해 둔 모델이라 효과의 증거로 보지 마세요. 실제 사람으로는 아직 시험하지 않았습니다.
- 일회성 정정만 있고 취향이 없는 네 번째 인물에게는 3번 모두 규칙을 만들지 않았습니다.

이걸 바탕으로 무언가 만드신다면 링크를 남겨 주시면 고맙겠습니다.

## 출처

- `interview-me` 스킬: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)(MIT), 수정 없음.
- `model-me`의 바탕: [OB1](https://github.com/NateBJones-Projects/OB1) `work-operating-model`, [yourself-skill](https://github.com/notdog1998/yourself-skill), 결정적 사건 면접법(Klein 외)과 레퍼토리 그리드(Kelly).
- `aha`: Deng·Brucks·Toubia 2026([arXiv 2602.20408](https://arxiv.org/abs/2602.20408)), 아이디어 다양성에 페르소나와 단계별 사고를 같이 쓰는 방법.
- 첫 사용 흐름을 만들며 비교한 것: [claude-reflect](https://github.com/BayramAnnakov/claude-reflect), [Emulo](https://github.com/ohad6k/emulo), [digital-twin](https://github.com/danielbentes/digital-twin), [Imprint](https://github.com/n33kos/imprint). 코드는 가져오지 않았습니다. 가려 놓고 비교하기는 기록에서 뽑은 프로필과 지어낸 프로필을 비교한 Emulo의 시험에서 배웠습니다.
- 확신도 있는 명제: GUM(General User Models) 연구에서 착안했습니다.

## 라이선스

[MIT](LICENSE). 끄려면 `/plugin uninstall know-me@know-me-starter`.
