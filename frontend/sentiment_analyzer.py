from textblob import TextBlob

class SentimentAnalyzer:
    def analyze(self, text: str):
        if not text or not text.strip():
            return ("Neutral", 0.5)
        try:
            polarity = TextBlob(text).sentiment.polarity
            if polarity > 0.1:
                return ("Positive", min((polarity + 1.0) / 2.0, 0.99))
            elif polarity < -0.1:
                return ("Negative", min(abs(polarity), 0.99))
            return ("Neutral", 0.5)
        except:
            return ("Neutral", 0.5)
