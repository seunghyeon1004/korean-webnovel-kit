"""novel-kit/scripts/measure.py 테스트. 표준 라이브러리만 쓴다.

실행: python3 -m unittest discover -s tests
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "novel-kit", "scripts", "measure.py",
)
spec = importlib.util.spec_from_file_location("measure", SCRIPT)
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, text, name="1화.md"):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path


class MeasureTest(TempDirTest):
    def run_measure(self, text, **options):
        return measure.measure(self.write(text), **options)

    def test_title_is_excluded_and_spaces_are_counted(self):
        r = self.run_measure("# 1화: 첫 배\n\n비가 온다.\n")
        self.assertEqual(r["제목"], "1화: 첫 배")
        self.assertEqual(r["글자수_공백포함"], len("비가 온다."))
        self.assertEqual(r["글자수_공백제외"], len("비가온다."))

    def test_line_numbers_match_the_original_file(self):
        long_line = "가" * 130
        with_title = self.run_measure("# 제목\n\n짧다.\n\n" + long_line)
        without_title = self.run_measure("짧다.\n" + long_line)
        self.assertEqual(with_title["긴문단"][0]["줄"], 5)
        self.assertEqual(without_title["긴문단"][0]["줄"], 2)

    def test_dialogue_ratio(self):
        r = self.run_measure("“가나다라마”\n바사아")
        # 따옴표 안 5자 / 공백 뺀 전체 10자
        self.assertEqual(r["대화비율"], 0.5)

    def test_long_paragraph_uses_mobile_line_width(self):
        text = "가" * 100
        self.assertEqual(self.run_measure(text)["긴문단"], [])
        found = self.run_measure(text, line_chars=20)["긴문단"]
        self.assertEqual(found[0]["모바일줄"], 5)

    def test_past_tense_run_is_broken_by_dialogue(self):
        five = "문을 열었다. 불을 켰다. 물을 마셨다. 창을 닫았다. 의자에 앉았다."
        # '마셨다'처럼 목록에 없는 활용은 세지 않으므로 목록에 있는 말로만 만든다
        listed = "문을 열었다. 밖을 봤다. 길을 갔다. 비가 왔다. 해가 났다."
        self.assertEqual(self.run_measure(five)["과거형종결_5연속이상"], [])
        self.assertEqual(
            self.run_measure(listed)["과거형종결_5연속이상"], [{"시작줄": 1, "연속": 5}]
        )
        broken = "문을 열었다. 밖을 봤다. 길을 갔다.\n“누구세요?”\n비가 왔다. 해가 났다."
        self.assertEqual(self.run_measure(broken)["과거형종결_5연속이상"], [])

    def test_native_numerals_before_minutes(self):
        r = self.run_measure("스물다섯 분 뒤에 배가 떠난다.\n마흔 초 동안 기다렸다.")
        self.assertEqual([x["줄"] for x in r["분초_고유어숫자"]], [1, 2])
        ok = self.run_measure("이십오 분 뒤에 배가 떠난다.\n손님 두 분이 내렸다.\n그는 스물 초반이다.")
        self.assertEqual(ok["분초_고유어숫자"], [])

    def test_silence_tics_and_scenes(self):
        r = self.run_measure("해원은 말없이 걸었다.\n문득, 그 순간 종이 울렸다.\n\n\n다음 날이다.")
        self.assertEqual(r["침묵패턴_횟수"], 1)
        self.assertEqual(r["버릇단어_몰림"][0]["단어"], ["문득", "순간"])
        self.assertEqual(r["장면수"], 2)

    def test_empty_file(self):
        r = self.run_measure("")
        self.assertEqual((r["글자수_공백포함"], r["장면수"], r["대화비율"]), (0, 0, 0.0))


class CommandLineTest(TempDirTest):
    def cli(self, *args):
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, SCRIPT, *args],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", env=env,
        )

    def test_json_with_previous_episode(self):
        prev = self.write("# 1화\n" + "가" * 600, "1화.md")
        cur = self.write("# 2화\n나", "2화.md")
        out = self.cli(cur, "--prev", prev, "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        r = json.loads(out.stdout)
        self.assertEqual(r["앞화_마지막500자"], "가" * 500)
        self.assertEqual(r["마지막500자"], "나")

    def test_missing_file_exits_with_2(self):
        out = self.cli(os.path.join(self.tmp.name, "없는화.md"))
        self.assertEqual(out.returncode, 2)
        self.assertIn("파일 없음", out.stderr)


if __name__ == "__main__":
    unittest.main()
