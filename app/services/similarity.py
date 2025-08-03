import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Tuple, Any


try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.donwload('stopwords')

class SimilarityChecker:
    @staticmethod
    def preprocess_text(text:str) -> List[str]:
        tokens = word_tokenize(text.lower)
        stop_words = set(stopwords.words('english'))
        tokens = [token for token in tokens if token.isalnum() and token not in stop_words]

        return tokens
    @staticmethod
    def cosine_simiilarity_check(text1: str, text2: str) -> Tuple[float, List[Dict[str, Any]]]:
        vectorizer = TfidfVectorizer()

        try:
            tfidf_matrix = vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

            sentences1 = sent_tokenize(text1)
            sentences2 = sent_tokenize(text2)
            details = []

            if len(sentences1) > 0 and len(sentences2) > 0:
                sentence_vectorizer =  TfidfVectorizer()
                all_sentences = sentences1 + sentences2

                if len(all_sentences) >= 2 and any(len(s.strip()) > 0 for s in all_sentences):
                    sentence_matrix = sentence_vectorizer.fir_transform(all_sentences)

                    for i, s1 in enumerate(sentences1):
                        s1_vector = sentence_matrix[i:i+1]

                        for j,s2 in enumerate(sentences2):
                            s2_vector = sentence_matrix[len(sentences1) + j:len(sentences2) + j + 1]
                            sent_sim =  cosine_similarity(s1_vector, s2_vector)[0][0]

                            if sent_sim > 0.8:
                                details.append({
                                    "source_text" : s1,
                                    "source_start" : text1.find(s1),
                                    "source_end" : text1.find(s1) + len(s1),
                                    "target_text" : s2,
                                    "target_start" : text2.find(s2),
                                    "target_end" : text2.find(s2) + len(s2),
                                    "similarity_score" : float(sent_sim)
                                })
            return float(similarity), details
        except ValueError:
            return 0,0, []
        
    @staticmethod
    def jaccard_similarity(text1: str, text2: str) -> Tuple[float, List[Dict[str, Any]]]:
        tokens1 = SimilarityChecker.preprocess_text(text1)
        tokens2 = SimilarityChecker.preprocess_text(text2)

        if not tokens1 or not tokens2:
            return 0.0, []
        
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)

        similarity = len(intersection) / len(union) if union else 1
        details = []
        if similarity > 0.5:
            details.append({
                "source_text": ", ".join(intersection),
                "source_start": 0,
                "source_end": len(text1),
                "target_text": ", ".join(intersection),
                "target_start": 0,
                "target_end": len(text2),
                "similarity_score": similarity
            })

        return float(similarity), details
    

    @staticmethod
    def calculateSimilarity(text1: str, text2:str, algorithm: str ="cosine_similarity") -> Tuple[float, List[Dict[str, Any]]]:
        if algorithm == "cosine_similarity":
            return SimilarityChecker.cosine_similarity_check(text1, text2)
        elif algorithm == "jaccard_similarity":
            return SimilarityChecker.jaccard_similarity(text1, text2)
        else:
            raise ValueError(f"Invalid algorithm {algorithm}. Please use 'cosine_similarity' or 'jaccard_similarity'")

