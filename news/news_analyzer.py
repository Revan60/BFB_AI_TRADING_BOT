from news.sentiment import (
    analyze_sentiment
)


def get_news_score(news_list):

    if not news_list:
        return 0

    total_score = 0

    for news in news_list:

        total_score += analyze_sentiment(
            news
        )

    return total_score


def get_news_signal(news_list):

    score = get_news_score(
        news_list
    )

    if score > 0:
        return "BULLISH"

    if score < 0:
        return "BEARISH"

    return "NEUTRAL"