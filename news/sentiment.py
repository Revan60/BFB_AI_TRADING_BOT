POSITIVE_WORDS = [
    "growth",
    "profit",
    "upgrade",
    "buy",
    "record"
]

NEGATIVE_WORDS = [
    "loss",
    "crash",
    "downgrade",
    "sell",
    "bankruptcy"
]
def analyze_sentiment(text):

    score = 0

    text = text.lower()

    for word in POSITIVE_WORDS:

        if word in text:
            score += 1

    for word in NEGATIVE_WORDS:

        if word in text:
            score -= 1

    return score