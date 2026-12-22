#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""novel-kit 원고 측정기.

글자 수, 모바일 가독성(문단 줄 수, 긴 문장, 대화 비율), 침묵 패턴, 리듬 신호를
숫자로 잰다. 판단은 하지 않는다. 판단은 style-check 스킬이 한다.
표준 라이브러리만 쓰고 파이썬 3.9 이상에서 돈다.

사용:
  python3 measure.py 원고/2화.md [--prev 원고/1화.md]
      [--line-chars 30] [--max-lines 4] [--long-sentence 60] [--json]

- 첫 줄이 '# '로 시작하면 제목으로 보고 뺀다.
- 글자 수는 공백 포함(플랫폼 기준)과 공백 제외를 함께 낸다.
- 장면 구분은 빈 줄 두 개 이상.
"""
import argparse
import json
import math
import re
import sys

# 침묵 패턴 (SILENCE 축). 작품 고유 표현은 style-check에서 더 본다.
SILENCE_PATTERNS = [
    "대답하지 않았", "아무 말", "침묵", "말없이", "말 없이", "입을 다물",
    "아무런 말도", "고개를 끄덕", "대꾸하지 않",
]
# 한 문단에 둘 이상이면 신호
TIC_WORDS = ["문득", "순간", "그제야", "어쩌면"]
# 대사 따옴표
QUOTE_RE = re.compile(r"[\"“「『]([^\"”」』]*)[\"”」』]")
SENT_SPLIT_RE = re.compile(r"(?<=[.?!…])\s+|(?<=[.?!][\"”'’」』])\s*")
PAST_END_RE = re.compile(r"(했|았|었|였|웠|겼|렸|졌|쳤|났|갔|왔|봤|됐)다[.]$")
HE_SHE_RE = re.compile(r"(?<![가-힣])그녀?(?:는|가|의|를|에게|도|와|랑)(?![가-힣])")
EM_DASH = "\u2014"

# 분과 초 앞에 온 고유어 숫자. 시는 고유어(세 시), 분과 초는 한자어(이십오 분, 사십 초)로 읽는다.
# '두 분'(사람)과 '스물 초반'(나이)은 빼려고, 한~네는 시간 표지가 뒤따를 때만 잡는다.
_UNITS = r"(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉)"
_BIG = (
    r"(?:스물|스무|서른|마흔|쉰|예순|일흔|여든|아흔)(?: ?" + _UNITS + r")?"
    r"|다섯|여섯|일곱|여덟|아홉"
    r"|열(?: ?" + _UNITS + r")?"
)
_SMALL = (
    r"(?:한|두|세|네) ?(?:분|초)"
    r"(?= ?(?:남|뒤|후|전|동안|만에|째|정도|쯤|늦|일찍|지나|걸))"
)
NATIVE_TIME_RE = re.compile(
    r"(?<![가-힣])(?:(?:" + _BIG + r") ?(?:분|초)(?!반|순|면|등|록|안|대|가|침|과|상)|" + _SMALL + r")"
)


def read_body(path):
    """(제목, 본문, 본문 첫 줄의 원본 줄 번호)를 돌려준다."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    title = ""
    first = 1
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        lines = lines[1:]
        first = 2
    while lines and not lines[0]:
        lines = lines[1:]
        first += 1
    body = "\n".join(lines).rstrip("\n")
    return title, body, first


def paragraphs_with_lineno(body, first):
    """(원본 줄 번호, 문단 텍스트) 목록."""
    return [
        (first + i, line.strip())
        for i, line in enumerate(body.split("\n"))
        if line.strip()
    ]


def split_sentences(par):
    return [s.strip() for s in SENT_SPLIT_RE.split(par) if s and s.strip()]


def past_tense_runs(sentences, minimum=5):
    """대사 밖 서술에서 과거형 종결이 minimum번 이상 이어진 곳."""
    runs, cur = [], []

    def close():
        if len(cur) >= minimum:
            runs.append({"시작줄": cur[0], "연속": len(cur)})
        cur.clear()

    for ln, s in sentences:
        if s[:1] not in "\"“「『" and PAST_END_RE.search(s):
            cur.append(ln)
        else:
            close()
    close()
    return runs


def measure(path, line_chars=30, max_lines=4, long_sentence=60):
    title, body, first = read_body(path)
    pars = paragraphs_with_lineno(body, first)
    no_space = len(re.sub(r"\s", "", body))

    # 대화 비율: 따옴표 안 글자(공백 제외) / 전체(공백 제외)
    dialogue_chars = sum(len(re.sub(r"\s", "", m.group(1))) for m in QUOTE_RE.finditer(body))
    dialogue_ratio = round(dialogue_chars / no_space, 3) if no_space else 0.0

    # 문단 줄 수 (모바일 한 줄 글자 기준 추정)
    long_pars = []
    for ln, p in pars:
        mobile_lines = math.ceil(len(p) / line_chars)
        if mobile_lines > max_lines:
            long_pars.append({"줄": ln, "모바일줄": mobile_lines, "앞부분": p[:30]})

    sentences = [(ln, s) for ln, p in pars for s in split_sentences(p)]
    long_sents = [
        {"줄": ln, "글자": len(s), "앞부분": s[:30]}
        for ln, s in sentences
        if len(s) > long_sentence
    ]

    silence = [
        {"줄": ln, "패턴": pat}
        for ln, p in pars
        for pat in SILENCE_PATTERNS
        for _ in range(p.count(pat))
    ]

    # 버릇 단어가 한 문단에 둘 이상
    tics = [
        {"줄": ln, "단어": [w for w in TIC_WORDS if w in p]}
        for ln, p in pars
        if sum(p.count(w) for w in TIC_WORDS) >= 2
    ]

    native_time = [
        {"줄": ln, "표현": m.group(0)}
        for ln, p in pars
        for m in NATIVE_TIME_RE.finditer(p)
    ]

    scenes = len(re.split(r"\n\s*\n\s*\n", body.strip())) if body.strip() else 0

    return {
        "파일": path,
        "제목": title,
        "글자수_공백포함": len(body),
        "글자수_공백제외": no_space,
        "문단수": len(pars),
        "장면수": scenes,
        "대화비율": dialogue_ratio,
        "긴문단": long_pars,
        "긴문장": long_sents,
        "과거형종결_5연속이상": past_tense_runs(sentences),
        "침묵패턴_횟수": len(silence),
        "침묵패턴": silence,
        "버릇단어_몰림": tics,
        "그_그녀_횟수": len(HE_SHE_RE.findall(body)),
        "분초_고유어숫자": native_time,
        "줄표_횟수": body.count(EM_DASH),
        "말줄임표_횟수": body.count("…") + body.count("......"),
        "첫200자": body[:200],
        "마지막500자": body[-500:],
    }


def print_report(r, max_lines, long_sentence):
    print(f"# 측정: {r['파일']} ({r['제목']})")
    print(f"글자 수: {r['글자수_공백포함']:,} (공백 제외 {r['글자수_공백제외']:,})")
    print(f"문단 {r['문단수']}, 장면 {r['장면수']}, 대화 비율 {r['대화비율']:.0%}")
    print(f"긴 문단(모바일 {max_lines}줄 초과): {len(r['긴문단'])}")
    for x in r["긴문단"][:8]:
        print(f"  L{x['줄']} {x['모바일줄']}줄: {x['앞부분']}…")
    print(f"긴 문장({long_sentence}자 초과): {len(r['긴문장'])}")
    for x in r["긴문장"][:8]:
        print(f"  L{x['줄']} {x['글자']}자: {x['앞부분']}…")
    print(f"과거형 종결 5연속 이상: {len(r['과거형종결_5연속이상'])}")
    for x in r["과거형종결_5연속이상"]:
        print(f"  L{x['시작줄']}부터 {x['연속']}문장")
    print(f"침묵 패턴: {r['침묵패턴_횟수']}")
    for x in r["침묵패턴"]:
        print(f"  L{x['줄']} {x['패턴']}")
    print(f"버릇 단어 몰림({'/'.join(TIC_WORDS)} 한 문단 2+): {len(r['버릇단어_몰림'])}")
    for x in r["버릇단어_몰림"]:
        print(f"  L{x['줄']} {', '.join(x['단어'])}")
    print(f"분과 초 앞 고유어 숫자(이십오 분처럼 한자어로): {len(r['분초_고유어숫자'])}")
    for x in r["분초_고유어숫자"]:
        print(f"  L{x['줄']} {x['표현']}")
    print(f"그/그녀: {r['그_그녀_횟수']}, 줄표: {r['줄표_횟수']}, 말줄임표: {r['말줄임표_횟수']}")
    if r.get("앞화_마지막500자"):
        print("\n## 앞 화 마지막 500자\n" + r["앞화_마지막500자"])
    print("\n## 첫 200자\n" + r["첫200자"])
    print("\n## 마지막 500자\n" + r["마지막500자"])


def main():
    ap = argparse.ArgumentParser(description="novel-kit 원고 측정기")
    ap.add_argument("path", help="잴 원고 파일")
    ap.add_argument("--prev", help="앞 화 원고 (마지막 500자를 함께 출력)")
    ap.add_argument("--line-chars", type=int, default=30, help="모바일 한 줄 글자 수")
    ap.add_argument("--max-lines", type=int, default=4, help="문단 최대 줄 수")
    ap.add_argument("--long-sentence", type=int, default=60, help="긴 문장으로 볼 글자 수")
    ap.add_argument("--json", action="store_true", help="JSON으로 출력")
    a = ap.parse_args()

    try:
        r = measure(a.path, a.line_chars, a.max_lines, a.long_sentence)
    except FileNotFoundError:
        print(f"파일 없음: {a.path}", file=sys.stderr)
        sys.exit(2)
    if a.prev:
        try:
            r["앞화_마지막500자"] = read_body(a.prev)[1][-500:]
        except FileNotFoundError:
            r["앞화_마지막500자"] = None

    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print_report(r, a.max_lines, a.long_sentence)


if __name__ == "__main__":
    main()
