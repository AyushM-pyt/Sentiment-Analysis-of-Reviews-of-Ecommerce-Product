import json
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

nltk.download("punkt")
nltk.download("stopwords")
nltk.download("wordnet")

stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


def preprocess_reviews():

    with open("reviews.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned_data = []
    review_counter = 1

    for r in data:

        # ---------- Validation ----------
        if not r.get("review_text") or not r.get("rating"):
            continue

        # ---------- Rating ----------
        rating_match = re.search(r'\d+', r["rating"])
        rating = int(rating_match.group()) if rating_match else None
        if rating is None:
            continue

        # ---------- Sentiment Label (weak supervision) ----------
        if rating >= 4:
            sentiment = "positive"
        elif rating == 3:
            sentiment = "neutral"
        else:
            sentiment = "negative"

        # ---------- Merge title + review ----------
        full_text = f'{r.get("title","")} {r["review_text"]}'.strip()

        # ---------- Text Cleaning ----------
        text = full_text.lower()
        text = re.sub(r'<.*?>', '', text)
        text = re.sub(r'http\S+', '', text)
        text = re.sub(r'[^a-z\s]', '', text)
        text = re.sub(r'\s+', ' ', text).strip()

        # ---------- Tokenization + Lemmatization ----------
        tokens = word_tokenize(text)
        tokens = [lemmatizer.lemmatize(t) for t in tokens if t not in stop_words]
        final_text = " ".join(tokens)

        # ---------- Helpful votes ----------
        helpful_votes = int(r.get("helpful_votes", 0))

        # ---------- Verified purchase ----------
        verified = int(r.get("verified_purchase", False))

        # ---------- Date normalization ----------
        days_ago = None
        if r.get("date"):
            num = re.search(r'\d+', r["date"])
            if num:
                n = int(num.group())
                if "month" in r["date"]:
                    days_ago = n * 30
                elif "day" in r["date"]:
                    days_ago = n

        # ---------- Final unified record ----------
        cleaned_data.append({
            "review_no": review_counter,
            "text": final_text,
            "rating": rating,
            "sentiment_label": sentiment,
            "verified_purchase": verified,
            "helpful_votes": helpful_votes,
            "days_ago": days_ago,
            "platform": r.get("platform")
        })
        review_counter +=1
    # ---------- Save ----------
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, indent=4)

    print(f"Preprocessing complete. Records saved: {len(cleaned_data)}")
if __name__ == "__main__":
    preprocess_reviews()
    with open("output.json",'r') as f:
        data= f
        

