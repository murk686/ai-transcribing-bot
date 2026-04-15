import pandas as pd
from collections import Counter
from wordcloud import WordCloud


def get_word_stats(text):

    words = text.lower().split()

    counter = Counter(words)

    common = counter.most_common(10)

    df = pd.DataFrame(common, columns=["Word", "Frequency"])

    return df


def generate_wordcloud(text):

    wc = WordCloud(
        width=800,
        height=400,
        background_color="black"
    ).generate(text)

    return wc