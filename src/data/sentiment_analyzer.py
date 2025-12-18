import re
from typing import Any, Dict, List

import nltk
import numpy as np
import pandas as pd
from textblob import TextBlob

from config.logging_config import get_logger

logger = get_logger(__name__)


class SentimentAnalyzer:
    """Analyze sentiment of news articles and text with lazy loading for heavy ML models"""

    def __init__(self, enable_transformers: bool = False):
        self.sentiment_pipeline = None
        self._transformers_enabled = enable_transformers
        self._transformers_initialized = False
        self._initialize_nltk()

    def _initialize_nltk(self):
        """Initialize NLTK resources"""
        try:
            nltk.data.find("vader_lexicon")
        except LookupError:
            nltk.download("vader_lexicon", quiet=True)

        try:
            nltk.data.find("punkt")
        except LookupError:
            nltk.download("punkt", quiet=True)

        try:
            nltk.data.find("stopwords")
        except LookupError:
            nltk.download("stopwords", quiet=True)

    def _initialize_transformers(self):
        """Initialize transformer-based sentiment analysis (lazy loaded)"""
        if self._transformers_initialized:
            return

        try:
            from transformers import pipeline
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="nlptown/bert-base-multilingual-uncased-sentiment",
                return_all_scores=True,
            )
            self._transformers_initialized = True
            logger.info("Initialized transformer sentiment pipeline")
        except Exception as e:
            logger.warning(f"Could not initialize transformer pipeline: {str(e)}")
            self.sentiment_pipeline = None

    def analyze_textblob(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using TextBlob"""
        try:
            blob = TextBlob(text)
            sentiment = blob.sentiment

            return {
                "polarity": sentiment.polarity,  # -1 to 1
                "subjectivity": sentiment.subjectivity,  # 0 to 1
                "sentiment": (
                    "positive"
                    if sentiment.polarity > 0.1
                    else "negative" if sentiment.polarity < -0.1 else "neutral"
                ),
            }
        except Exception as e:
            logger.error(f"Error in TextBlob analysis: {str(e)}")
            return {"polarity": 0.0, "subjectivity": 0.0, "sentiment": "neutral"}

    def analyze_vader(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using VADER"""
        try:
            from nltk.sentiment.vader import SentimentIntensityAnalyzer

            sia = SentimentIntensityAnalyzer()

            scores = sia.polarity_scores(text)

            return {
                "compound": scores["compound"],
                "positive": scores["pos"],
                "negative": scores["neg"],
                "neutral": scores["neu"],
                "sentiment": (
                    "positive"
                    if scores["compound"] > 0.05
                    else "negative" if scores["compound"] < -0.05 else "neutral"
                ),
            }
        except Exception as e:
            logger.error(f"Error in VADER analysis: {str(e)}")
            return {
                "compound": 0.0,
                "positive": 0.0,
                "negative": 0.0,
                "neutral": 0.0,
                "sentiment": "neutral",
            }

    def analyze_transformers(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using transformers (lazy loaded on first use)"""
        # Lazy load transformers only when needed
        if self._transformers_enabled and not self._transformers_initialized:
            self._initialize_transformers()

        if not self.sentiment_pipeline:
            logger.debug("Transformer pipeline not available, skipping transformer analysis")
            return {"error": "Transformer pipeline not initialized", "sentiment_score": 0.0, "confidence": 0.0}

        try:
            # Truncate text if too long (BERT has token limits)
            text = text[:512] if len(text) > 512 else text

            results = self.sentiment_pipeline(text)

            if results and len(results) > 0:
                scores = results[0]
                # Convert star ratings to sentiment scores
                sentiment_map = {
                    "1 star": -1.0,
                    "2 stars": -0.5,
                    "3 stars": 0.0,
                    "4 stars": 0.5,
                    "5 stars": 1.0,
                }

                # Find the highest scoring label
                max_score = max(scores, key=lambda x: x["score"])
                sentiment_score = sentiment_map.get(max_score["label"], 0.0)

                return {
                    "sentiment_score": sentiment_score,
                    "confidence": max_score["score"],
                    "all_scores": scores,
                }
            else:
                return {"sentiment_score": 0.0, "confidence": 0.0, "all_scores": []}

        except Exception as e:
            logger.error(f"Error in transformer analysis: {str(e)}")
            return {"sentiment_score": 0.0, "confidence": 0.0, "all_scores": []}

    def analyze_article(self, title: str, content: str = "") -> Dict[str, Any]:
        """Comprehensive sentiment analysis of an article"""
        # Combine title and content
        full_text = f"{title}. {content}" if content else title

        # Clean text
        full_text = self._clean_text(full_text)

        # Perform multiple analyses
        textblob_result = self.analyze_textblob(full_text)
        vader_result = self.analyze_vader(full_text)
        transformer_result = self.analyze_transformers(full_text)

        # Combine results
        combined_score = self._combine_sentiment_scores(
            [
                textblob_result["polarity"],
                vader_result["compound"],
                transformer_result.get("sentiment_score", 0.0),
            ]
        )

        # Determine overall sentiment
        if combined_score > 0.1:
            overall_sentiment = "positive"
        elif combined_score < -0.1:
            overall_sentiment = "negative"
        else:
            overall_sentiment = "neutral"

        result = {
            "overall_sentiment": overall_sentiment,
            "combined_score": combined_score,
            "confidence": self._calculate_confidence(
                [textblob_result, vader_result, transformer_result]
            ),
            "methods": {  # For backward compatibility
                "textblob": textblob_result,
                "vader": vader_result,
                "transformers": transformer_result,
            },
            "analyses": {
                "textblob": textblob_result,
                "vader": vader_result,
                "transformers": transformer_result,
            },
            "word_count": len(full_text.split()),
            "analyzed_at": str(pd.Timestamp.now()),
        }

        logger.debug(
            f"Analyzed article sentiment: {overall_sentiment} ({combined_score:.3f})"
        )
        return result

    def _clean_text(self, text: str) -> str:
        """Clean text for analysis"""
        # Remove URLs
        text = re.sub(r"http\S+", "", text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r"[^\w\s.,!?-]", "", text)
        # Remove extra whitespace
        text = " ".join(text.split())
        return text

    def _combine_sentiment_scores(self, scores: List[float]) -> float:
        """Combine multiple sentiment scores"""
        # Remove None values
        valid_scores = [s for s in scores if s is not None]

        if not valid_scores:
            return 0.0

        # Use weighted average (more weight to transformer if available)
        if len(valid_scores) == 3:
            return 0.3 * valid_scores[0] + 0.3 * valid_scores[1] + 0.4 * valid_scores[2]
        else:
            return np.mean(valid_scores)

    def _calculate_confidence(self, analyses: List[Dict]) -> float:
        """Calculate confidence in the sentiment analysis"""
        confidences = []

        for analysis in analyses:
            if "confidence" in analysis:
                confidences.append(analysis["confidence"])
            elif "subjectivity" in analysis:
                # For TextBlob, higher subjectivity means more confidence
                confidences.append(min(analysis["subjectivity"] + 0.5, 1.0))
            elif "compound" in analysis:
                # For VADER, absolute compound score indicates confidence
                confidences.append(abs(analysis["compound"]))

        return np.mean(confidences) if confidences else 0.5

    def analyze_multiple_articles(
        self, articles: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """Analyze sentiment for multiple articles"""
        results = []

        for article in articles:
            title = article.get("title", "")
            content = article.get("content", "") or article.get("description", "")

            if title:
                analysis = self.analyze_article(title, content)
                analysis["article_title"] = title
                analysis["article_url"] = article.get("url", "")
                results.append(analysis)

        logger.info(f"Analyzed sentiment for {len(results)} articles")
        return results

    def get_sentiment_summary(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get summary statistics of sentiment analyses"""
        if not analyses:
            return {}

        sentiments = [a["overall_sentiment"] for a in analyses]
        scores = [a["combined_score"] for a in analyses]
        confidences = [a["confidence"] for a in analyses]

        sentiment_counts = {
            "positive": sentiments.count("positive"),
            "negative": sentiments.count("negative"),
            "neutral": sentiments.count("neutral"),
        }

        return {
            "total_articles": len(analyses),
            "sentiment_distribution": sentiment_counts,
            "average_score": np.mean(scores),
            "average_confidence": np.mean(confidences),
            "score_std": np.std(scores),
            "dominant_sentiment": max(sentiment_counts, key=sentiment_counts.get),
        }
