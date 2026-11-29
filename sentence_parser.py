import re

DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

SALE_WORDS = {
    "bika", "bike", "bikri", "bikree", "becha", "bechi", "beche", "bech",
    "sale", "sold", "sell", "बिका", "बिके", "बिक्री", "बेचा", "बेची", "बेचे",
    "विकला", "विकले", "विकलं", "विकली", "विकलो",
}
EXPENSE_WORDS = {
    "kharch", "kharcha", "kharche", "expense", "spent", "spend", "kharidi",
    "खर्च", "खर्चा", "खर्चे", "खरीदा",
}
CASH_WORDS = {"cash", "nakad", "nakadi", "कैश", "नकद", "नगद", "रोख", "रोखीने"}
UPI_WORDS = {
    "upi", "gpay", "googlepay", "phonepe", "paytm", "online",
    "यूपीआई", "यूपीआय", "युपीआई", "युपीआय", "जीपे", "फोनपे", "पेटीएम",
    "ऑनलाइन",
}
CATEGORY_WORDS = {
    "stock": {"stock", "maal", "saaman", "samaan", "सामान", "माल", "स्टॉक"},
    "transport": {
        "transport", "auto", "petrol", "diesel", "rickshaw", "bhada", "kiraaya",
        "ट्रांसपोर्ट", "ऑटो", "पेट्रोल", "भाड़ा", "रिक्षा", "रिक्शा", "वाहतूक",
    },
    "food": {
        "food", "khana", "khaana", "chai", "tea", "nashta",
        "खाना", "चाय", "नाश्ता", "चहा", "जेवण",
    },
    "rent": {"rent", "kiraya", "किराया", "भाडे"},
    "utilities": {"bijli", "electricity", "light", "bill", "बिजली", "बिल", "वीज"},
}
BIG_NUMBER_WORDS = {
    "hazar", "hazaar", "hajar", "sau", "lakh", "lac", "thousand", "hundred",
    "हज़ार", "हजार", "सौ", "लाख", "शे", "शंभर",
}


def find_amount(text):
    """Return (amount, warning). Never guesses: unclear means (None, reason)."""
    numbers = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    numbers = [n.rstrip(",") for n in numbers]
    if not numbers:
        return None, "Amount nahi mila."
    if len(set(numbers)) > 1:
        return None, "Kai amounts mile. Sahi amount khud likhiye."
    number = numbers[0]
    if "." in number:
        return None, "Poore rupaye mein likhiye."
    words = set(re.split(r"[\s,.।!?]+", text.lower()))
    if words & BIG_NUMBER_WORDS or re.search(r"\d\s*k\b", text.lower()):
        return None, "Amount poore number mein likhiye, jaise 2000."
    return int(number.replace(",", "")), None


def parse_sentence(text):
    """Turn one sentence into a draft entry. Anything unclear stays None."""
    text = text.translate(DEVANAGARI_DIGITS)
    words = set(re.split(r"[\s,.।!?₹]+", text.lower()))

    is_sale = bool(words & SALE_WORDS)
    is_expense = bool(words & EXPENSE_WORDS)
    if is_sale and not is_expense:
        entry_type = "cash_sale"
    elif is_expense and not is_sale:
        entry_type = "expense"
    elif not is_sale and any(
        words & CATEGORY_WORDS[name]
        for name in ("transport", "food", "rent", "utilities")
    ):
        entry_type = "expense"
    else:
        entry_type = None

    has_cash = bool(words & CASH_WORDS)
    has_upi = bool(words & UPI_WORDS)
    if has_cash and not has_upi:
        payment_mode = "cash"
    elif has_upi and not has_cash:
        payment_mode = "upi"
    else:
        payment_mode = None

    amount, amount_warning = find_amount(text)

    category = None
    if entry_type == "expense":
        category = "other"
        for name, keywords in CATEGORY_WORDS.items():
            if words & keywords:
                category = name
                break

    missing = []
    if entry_type is None:
        missing.append("entry_type")
    if amount is None:
        missing.append("amount")
    if payment_mode is None:
        missing.append("payment_mode")

    return {
        "entry_type": entry_type,
        "amount": amount,
        "payment_mode": payment_mode,
        "category": category,
        "missing": missing,
        "warning": amount_warning,
    }