# korean-webnovel-kit

한국어 웹소설을 연재할 때 콘티, 원고, 점검, 설정 장부 정리를 단계별로 돕는 Claude Code 플러그인(novel-kit)입니다. 작품 폴더에 둔 설정 파일을 매번 먼저 읽고 앞 화와 어긋난 숫자나 인물이 아직 모르는 정보를 원문 인용과 함께 찾아 줍니다.

## 설치

[Claude Code](https://code.claude.com/docs)와 파이썬 3.9 이상이 필요합니다. 따로 설치할 파이썬 패키지는 없습니다.

```
claude plugin marketplace add seunghyeon1004/korean-webnovel-kit
claude plugin install novel-kit@korean-webnovel-kit
```

처음 쓸 때 플러그인 폴더에 있는 틀과 프리셋을 읽어도 되는지 물으면 허용합니다. 거부하면 스킬이 틀을 보지 못해 정해진 형식과 다른 파일을 만듭니다.

Codex 검토까지 쓰려면 Codex CLI를 설치하고 로그인해 둡니다. 없어도 나머지는 모두 돌아갑니다.

## 첫 화까지 가는 순서

1. 작품을 둘 빈 폴더를 만들고 그 안에서 `claude`를 실행합니다.
2. `/novel-kit:setup-work`를 부릅니다. 제목, 장르 프리셋, 화당 글자 수를 물어보고 아래 뼈대를 만듭니다.
3. `바이블.md`에 핵심 설정, 세계 규칙, 인물, 아크 표를 채웁니다. 이 부분은 작가가 정해야 합니다.
4. (권장) "뼈대검토 절차대로 화별 한 줄 계획을 검토해 줘"라고 시킵니다. 원고를 쓰기 전에 늘어지는 화를 찾는 단계입니다.
5. `/novel-kit:plan-episode 1`로 1화 콘티를 짭니다. 읽어 보고 마음에 안 드는 곳을 고칩니다.
6. `/novel-kit:write-episode 1`로 원고를 씁니다. 쓰기 직전에 필요한 자료를 모으는 일은 알아서 합니다.
7. `/novel-kit:continuity-check 1`과 `/novel-kit:style-check 1`로 점검합니다.

6번과 7번을 한 번에 하려면 `/novel-kit:episode-gate 1`을 부릅니다. 마지막에 통과인지 보류인지 알려 줍니다.

```
<작품>/
├── 작품설정.md      프리셋, 글자 범위, 정본 우선순위, 금지 사항, 파일 경로
├── CLAUDE.md        작업 순서와 세션 규칙
├── 바이블.md        핵심 설정, 세계 규칙, 고정된 숫자, 인물, 아크 표
├── 문체.md          문장 규칙과 AI 문체 금지 목록
├── 콘티/  원고/
├── 세션/            작업 메모, 컨텍스트 팩, 검토 기록
└── 장부/            복선, 인물상태, 지식상태, 물건상태, 수치, 타임라인, 용어, 말투DNA 등
```

이미 연재하던 작품에도 붙일 수 있습니다. 이때 `setup-work`는 `작품설정.md`만 새로 만들고 있던 파일은 건드리지 않습니다. 채운 모습은 [예시 작품설정](novel-kit/examples/작품설정.md)에서 볼 수 있습니다. 예시에 나오는 작품은 지어낸 것입니다.

## 스킬

모두 `/novel-kit:이름`으로 부릅니다. "3화 콘티 짜 줘"처럼 말로 해도 됩니다.

| 스킬 | 하는 일 |
| --- | --- |
| `setup-work` | 새 작품 뼈대를 만들거나, 기존 작품에 작품설정.md만 추가 |
| `plan-episode` | 한 화의 콘티. 장면마다 목표, 방해, 결과를 정하고 화 끝 갈고리의 유형과 강도를 정함 |
| `context-pack` | 쓰기 직전 자료 묶음. 앞 화 마지막 500자, 숫자와 출처, 인물 상태, 누가 무엇을 아는지, 피할 표현. 뒤 화 정보는 뺌 |
| `write-episode` | 콘티와 자료 묶음을 보고 원고를 쓰고 장부를 갱신 |
| `continuity-check` | 시간과 숫자를 표로 뽑아 검산. 아는 것, 생사, 물건, 복선 순서가 어긋난 곳을 보고 |
| `manuscript-audit` | 바이블 없이 원고만 읽고 독자에게 보여 준 적 없는 정보로 전개한 곳을 찾음 |
| `style-check` | AI 문체, 번역투, 말투와 호칭, 모바일 가독성, 화 끝 갈고리 점검과 수정 |
| `voice-dna` | 원고에서 인물별 말투를 뽑아 정리하고 인물 입체성을 0~10으로 채점 |
| `ledger-maintain` | 최근 20화만 본 장부에 두고 오래된 기록을 요약해 옮김 |
| `codex-review` | 다른 모델(Codex)에게 원고나 콘티 검토를 맡김. 기본은 꺼져 있음 |
| `fresh-reader` | 설정을 모르는 독자 에이전트에게 원고만 읽혀 헷갈린 곳과 지루한 곳을 받음 |
| `rewrite-scope` | 설정을 바꿨을 때 고쳐야 할 미발행 화를 찾아 등급을 매김 |
| `episode-gate` | 한 화를 원고부터 점검, 검토, 기록까지 이어서 진행하고 통과나 보류를 판정 |

`episode-gate N 무인`으로 부르면 질문하지 않고 진행합니다. 출력 첫 줄이 `관문: N화 통과`, `보류`, `건너뜀` 중 하나라서 스크립트가 읽을 수 있습니다.

글자 수, 대화 비율, 긴 문단은 [`measure.py`](novel-kit/scripts/measure.py)가 셉니다. 혼자서도 돌아갑니다.

```
python3 novel-kit/scripts/measure.py 원고/1화.md
```

## 장르 프리셋

프리셋은 매 화 보상, 리듬, 갈고리 선호, 점검 비중, 대화 비율, 첫 화 규칙을 정합니다. 작품설정과 부딪치면 작품설정이 이깁니다.

| 프리셋 | 맞는 작품 |
| --- | --- |
| `sf-현판` | 능력과 규칙으로 문제를 푸는 SF와 현대판타지 |
| `현판-사이다` | 능력 체계 없이 돈, 실력, 사람으로 되갚는 현대물 |
| `럽코` | 두 사람의 거리가 화마다 조금씩 변하는 러브코미디 |

새 장르는 `novel-kit/presets/`에 파일 하나를 더하면 됩니다. 가까운 프리셋을 복사해 같은 절 제목을 유지한 채 내용을 바꾸고, 작품설정의 `장르_프리셋`에 확장자를 뺀 파일 이름을 적습니다. 보태 주실 분은 [CONTRIBUTING.md](CONTRIBUTING.md)를 봐 주세요.

## 한계

- 독자 채점과 훅 강도는 AI가 매긴 점수입니다. 실제 독자의 반응을 예측하지 못합니다.
- 연속성 점검도 놓치는 것이 있습니다. 올리기 전에 직접 읽어야 합니다.
- `episode-gate`는 한 화에 서브에이전트를 여러 번 불러 사용량을 많이 씁니다. 처음에는 스킬을 하나씩 불러 보세요.
- `codex-review`를 켜면 원고와 설정 파일을 Codex가 읽습니다. 그래서 기본값은 꺼짐입니다.
- `measure.py`는 정해진 패턴만 셉니다. 모바일 줄 수는 한 줄 30자를 가정한 추정치입니다.
- 작품 등록, 발행, 댓글 수집 기능은 없습니다.

AI로 쓴 글을 플랫폼에 올릴 때는 그 플랫폼의 AI 사용 규정을 먼저 확인하세요.

## 출처와 라이선스

아이디어를 빌려 우리 말로 다시 썼습니다. 원문을 그대로 옮기지 않았습니다.

- [MJbae/awesome-novel-studio](https://github.com/MJbae/awesome-novel-studio) (Apache License 2.0): 12축 진단(BANNED, VOICE, TITLE, SILENCE, TRANS, HOOK, OPENING, MOBILE 등)과 등급, 수치 교차검증 정본 우선순위와 `[충돌미해소]` 태그, 캐릭터 대화 DNA(사고 패턴, 상황별 반응 경로, 변주 규칙), 캐릭터 입체성 0~10 채점표, 설정문서 변경 영향 등급(CRITICAL/MAJOR/MINOR), 연속성 브리지(앞 화 마지막 500자, 비언어 반복 메모리, 사이다/고구마 연속), alive-enhancer(메아리 대화, 침묵을 비언어로 교체, 20화 롤링 창 아카이브), platform-optimizer(훅 강도 1~5와 3 미만 교정, 첫 1,000자 훅 응답), plot-hook-engineer(유료 전환 ±3화 집중). 이 저장소의 해당 부분은 Apache-2.0 저작물을 변형한 것이며, 변형했음을 여기 밝힙니다. 원 라이선스: http://www.apache.org/licenses/LICENSE-2.0
- [danjdewhurst/story-skills](https://github.com/danjdewhurst/story-skills) (MIT License, Copyright (c) 2026 Daniel Dewhurst): 약속(복선)의 심음, 회수, 상태와 심기 전 회수 및 회수 지연 경고, 인물 지식 상태(learned-in), 사후 등장과 사후 학습 검사, 물건 상태, 장면 결과(yes/no/yes-but/no-and)와 쉬운 승리 연속 경고, 화 끝 훅 유형과 해소형 연속 경고, 컨텍스트 묶음에서 미래 정보 제외, 독자 미공개 사실 "do not reveal". MIT 고지: 위 저작권 표시와 허가 표시는 소프트웨어의 모든 사본 또는 상당 부분에 포함되어야 합니다.

novel-kit 자체는 MIT License([LICENSE](LICENSE), Copyright (c) 2026 seunghyeon)입니다. 두 원 저작물의 라이선스 전문은 [LICENSES/](LICENSES/)에 있습니다.
