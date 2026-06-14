import re
from bs4 import BeautifulSoup
import distance
from fuzzywuzzy import fuzz
import os
import pickle
import numpy as np
import nltk
from scipy.sparse import hstack, csr_matrix

try:
    nltk.data.find('corpora/stopwords')
except:
    nltk.download('stopwords')

from nltk.corpus import stopwords
STOP_WORDS = set(stopwords.words("english"))
SAFE_DIV = 0.0001

BASE_DIR = os.path.dirname(__file__)

tfidf_path = os.path.join(BASE_DIR, "..", "tfidf.pkl")
model_path = os.path.join(BASE_DIR, "..", "model_xgb.pkl")
tfidf = pickle.load(open(tfidf_path, "rb"))
model = pickle.load(open(model_path, "rb"))


def preprocess(q):
    q = str(q).lower().strip()
    q = q.replace('%', ' percent')
    q = q.replace('$', ' dollar ')
    q = q.replace('₹', ' rupee ')
    q = q.replace('€', ' euro ')
    q = q.replace('@', ' at ')
    q = q.replace('[math]', '')
    q = q.replace(',000,000,000 ', 'b ')
    q = q.replace(',000,000 ', 'm ')
    q = q.replace(',000 ', 'k ')
    q = re.sub(r'([0-9]+)000000000', r'\1b', q)
    q = re.sub(r'([0-9]+)000000', r'\1m', q)
    q = re.sub(r'([0-9]+)000', r'\1k', q)
    contractions = {
        "ain't": "am not", "aren't": "are not", "can't": "can not",
        "couldn't": "could not", "didn't": "did not", "doesn't": "does not",
        "don't": "do not", "hadn't": "had not", "hasn't": "has not",
        "haven't": "have not", "he's": "he is", "i'm": "i am",
        "i've": "i have", "isn't": "is not", "it's": "it is",
        "let's": "let us", "shouldn't": "should not", "wasn't": "was not",
        "we're": "we are", "we've": "we have", "weren't": "were not",
        "what's": "what is", "who's": "who is", "won't": "will not",
        "wouldn't": "would not", "you'd": "you would", "you're": "you are",
        "you've": "you have"
    }
    q = ' '.join(contractions.get(w, w) for w in q.split())
    q = q.replace("'ve", " have").replace("n't", " not").replace("'re", " are").replace("'ll", " will")
    q = BeautifulSoup(q, 'html.parser').get_text()
    q = re.sub(r'\W', ' ', q).strip()
    return q


def fetch_token_features(q1, q2):
    t1, t2 = q1.split(), q2.split()
    if not t1 or not t2: return [0.0] * 8
    w1 = set(w for w in t1 if w not in STOP_WORDS)
    w2 = set(w for w in t2 if w not in STOP_WORDS)
    s1 = set(w for w in t1 if w in STOP_WORDS)
    s2 = set(w for w in t2 if w in STOP_WORDS)
    cwc = len(w1 & w2); csc = len(s1 & s2); ctc = len(set(t1) & set(t2))
    return [
        cwc / (min(len(w1), len(w2)) + SAFE_DIV),
        cwc / (max(len(w1), len(w2)) + SAFE_DIV),
        csc / (min(len(s1), len(s2)) + SAFE_DIV),
        csc / (max(len(s1), len(s2)) + SAFE_DIV),
        ctc / (min(len(t1), len(t2)) + SAFE_DIV),
        ctc / (max(len(t1), len(t2)) + SAFE_DIV),
        int(t1[-1] == t2[-1]),
        int(t1[0] == t2[0])
    ]


def fetch_length_features(q1, q2):
    t1, t2 = q1.split(), q2.split()
    if not t1 or not t2: return [0.0] * 3
    strs = list(distance.lcsubstrings(q1, q2))
    longest = len(strs[0]) if strs else 0
    return [
        abs(len(t1) - len(t2)),
        (len(t1) + len(t2)) / 2,
        longest / (min(len(q1), len(q2)) + 1)
    ]


def fetch_fuzzy_features(q1, q2):
    return [
        fuzz.QRatio(q1, q2),
        fuzz.partial_ratio(q1, q2),
        fuzz.token_sort_ratio(q1, q2),
        fuzz.token_set_ratio(q1, q2)
    ]


def predict(q1, q2, threshold=0.45):
    """
    Returns a dict with:
      - prob         : float 0-1, probability of being duplicate
      - is_duplicate : bool
      - common_words : list of shared meaningful words (for display)
      - word_overlap : float 0-1
    """
    q1p = preprocess(q1)
    q2p = preprocess(q2)

    w1 = set(q1p.split()); w2 = set(q2p.split())
    common = len(w1 & w2); total = len(w1) + len(w2)

    eng = (
        [len(q1p), len(q2p), len(q1p.split()), len(q2p.split()),
         common, total, round(common / (total + SAFE_DIV), 2)]
        + fetch_token_features(q1p, q2p)
        + fetch_length_features(q1p, q2p)
        + fetch_fuzzy_features(q1p, q2p)
    )

    v1 = tfidf.transform([q1p])
    v2 = tfidf.transform([q2p])
    features = hstack([csr_matrix(eng), abs(v1 - v2), v1.multiply(v2)])

    prob = float(model.predict_proba(features)[0][1])

    # meaningful word overlap for display
    mw1 = set(w for w in q1p.split() if w not in STOP_WORDS)
    mw2 = set(w for w in q2p.split() if w not in STOP_WORDS)
    common_words = sorted(mw1 & mw2)
    word_overlap = len(mw1 & mw2) / max(len(mw1 | mw2), 1)

    return {
        "prob":         prob,
        "is_duplicate": prob >= threshold,
        "common_words": common_words,
        "word_overlap": word_overlap,
    }