import unittest

from answer_parser import parse_answer


class AnswerParserTests(unittest.TestCase):
    def test_yes_answers(self):
        for text in ["haan", "Haan, ye UPI se aaya tha.", "yes", "हाँ", "होय", "ji"]:
            self.assertEqual(parse_answer(text), "yes", text)

    def test_no_answers(self):
        for text in ["nahi", "Nahi, cash tha.", "no", "नहीं", "नाही"]:
            self.assertEqual(parse_answer(text), "no", text)

    def test_unsure_answers(self):
        for text in ["pata nahi", "Mujhe pata nahi", "not sure", "shayad haan",
                     "पता नहीं", "yaad nahi"]:
            self.assertEqual(parse_answer(text), "unsure", text)

    def test_unclear_answers_return_none(self):
        for text in ["", "kya?", "haan nahi", "300 cash"]:
            self.assertIsNone(parse_answer(text), text)


if __name__ == "__main__":
    unittest.main()