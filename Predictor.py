import requests
from bs4 import BeautifulSoup

url = 'https://www.flipkart.com/samsung-galaxy-s24-fe-5g-graphite-128-gb/p/itme960199e26f23?pid=MOBH4ZG33EBNZKS7&lid=LSTMOBH4ZG33EBNZKS751CITE&marketplace=FLIPKART&store=tyy%2F4io&srno=b_1_1&otracker=CLP_BannerX3&fm=organic&iid=f16b790d-6dd2-4b8a-9df0-5f7050846d47.MOBH4ZG33EBNZKS7.SEARCH&ppt=clp&ppn=mobile-phones-store&ssid=x3dgg6biq80000001753788473386'
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

reviews = []
for review in soup.find_all('div', class_='review'):
    text = review.find('p', class_='review-text').get_text()
    reviews.append(text)

import re
import nltk
nltk.download('stopwords')
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

def preprocess_review(review):
       review = re.sub(r'<.*?>', '', review)  # Remove HTML tags
       review = re.sub(r'[^a-zA-Z\s]', '', review)  # Remove special characters
       tokens = review.lower().split()
       tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
       return ' '.join(tokens)
   
cleaned_reviews = [preprocess_review(review) for review in reviews]

nltk.download('vader_lexicon')
from nltk.sentiment import SentimentIntensityAnalyzer

sia = SentimentIntensityAnalyzer()
sentiments = [sia.polarity_scores(review) for review in cleaned_reviews]

import matplotlib.pyplot as plt

positive = sum(1 for sentiment in sentiments if sentiment['compound'] > 0.05)
negative = sum(1 for sentiment in sentiments if sentiment['compound'] < -0.05)
neutral = len(sentiments) - positive - negative

labels = ['Positive', 'Negative', 'Neutral']
sizes = [positive, negative, neutral]

plt.pie(sizes, labels=labels, autopct='%1.1f%%')
plt.title('Sentiment Distribution')
plt.show()
   