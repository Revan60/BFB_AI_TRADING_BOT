from news.sentiment import (
    analyze_sentiment
)


def get_news_score(news_list):

    total_score = 0

    for news in news_list:

        total_score += analyze_sentiment(
            news
        )

    return total_score