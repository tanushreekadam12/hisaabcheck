import re

YES_WORDS = {
    "haan", "han", "ha", "haa", "haanji", "ji", "yes", "yeah", "yep",
    "bilkul", "हाँ", "हां", "हा", "जी", "बिल्कुल", "होय", "हो",
}
NO_WORDS = {
    "nahi", "nahin", "nahii", "no", "nope",
    "नहीं", "नही", "नाही", "नको",
}
UNSURE_WORDS = {"shayad", "maybe", "शायद", "कदाचित"}
UNSURE_PHRASES = [
    "pata nahi", "pata nahin", "pta nahi", "maloom nahi", "malum nahi",
    "yaad nahi", "not sure", "dont know", "don't know", "do not know",
    "no idea", "पता नहीं", "पता नही", "याद नहीं", "माहित नाही",
    "माहीत नाही", "कळत नाही", "आठवत नाही",
]


def parse_answer(text):
    """Return 'yes', 'no', 'unsure', or None when the answer is unclear."""
    text = text.lower().replace("’", "'")

    for phrase in UNSURE_PHRASES:
        if phrase in text:
            return "unsure"

    words = set(re.split(r"[\s,.।!?]+", text))
    if words & UNSURE_WORDS:
        return "unsure"

    has_yes = bool(words & YES_WORDS)
    has_no = bool(words & NO_WORDS)
    if has_yes and not has_no:
        return "yes"
    if has_no and not has_yes:
        return "no"
    return None