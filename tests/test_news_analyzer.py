from news.news_analyzer import (
    get_news_score,
    get_news_signal
)

news = [
    "Company reports record profit growth",
    "Stock upgraded by analysts"
]

print(
    get_news_score(news)
)

print(
    get_news_signal(news)
)