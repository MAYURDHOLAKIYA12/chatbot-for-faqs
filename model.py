import os
import json
import re
import threading
import numpy as np
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class FAQModel:
    """
    A singleton class representing the AI model for FAQ matching and management.
    Uses SentenceTransformer and NLTK for semantic similarity searching.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        """Ensure only one instance of FAQModel is created (Singleton Pattern)."""
        with cls._lock:
            if not cls._instance:
                cls._instance = super(FAQModel, cls).__new__(cls)
            return cls._instance

    def __init__(self, faq_file_path=None):
        """
        Initializes the FAQModel, downloads required NLTK packages,
        loads the SentenceTransformer model, and pre-embeds the existing FAQs.
        """
        # Ensure initialization logic runs only once
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        self.lock = threading.Lock()
        
        # Set database paths
        if faq_file_path:
            self.faq_file_path = faq_file_path
        else:
            # Default to the sibling faq.json
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.faq_file_path = os.path.join(current_dir, "faq.json")

        # Download NLTK data quietly
        try:
            nltk.download("punkt", quiet=True)
            nltk.download("stopwords", quiet=True)
            # Fetch punkt_tab to avoid download errors in newer nltk versions
            nltk.download("punkt_tab", quiet=True)
        except Exception as e:
            print(f"Warning: NLTK download issue: {e}")

        # Set English stopwords list
        try:
            self.stop_words = set(stopwords.words("english"))
        except Exception:
            # Fallback stop words list if nltk corpus download has issues
            self.stop_words = {"i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours", 
                              "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers", 
                              "herself", "it", "its", "itself", "they", "them", "their", "theirs", "themselves", 
                              "what", "which", "who", "whom", "this", "that", "these", "those", "am", "is", "are", 
                              "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does", 
                              "did", "doing", "a", "an", "the", "and", "but", "if", "or", "because", "as", "until", 
                              "while", "of", "at", "by", "for", "with", "about", "against", "between", "into", 
                              "through", "during", "before", "after", "above", "below", "to", "from", "up", "down", 
                              "in", "out", "on", "off", "over", "under", "again", "further", "then", "once", "here", 
                              "there", "when", "where", "why", "how", "all", "any", "both", "each", "few", "more", 
                              "most", "other", "some", "such", "no", "nor", "not", "only", "own", "same", "so", 
                              "than", "too", "very", "s", "t", "can", "will", "just", "don", "should", "now"}

        # Load SentenceTransformer model
        # using the requested all-MiniLM-L6-v2 model
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        # Load and embed current FAQ entries
        self.faqs = []
        self.cached_embeddings = None
        self._load_faqs()
        self._compute_all_embeddings()
        
        self._initialized = True

    def _load_faqs(self):
        """Loads FAQ questions and answers from the JSON file."""
        if os.path.exists(self.faq_file_path):
            try:
                with open(self.faq_file_path, "r", encoding="utf-8") as f:
                    self.faqs = json.load(f)
            except Exception as e:
                print(f"Error loading faq.json: {e}")
                self.faqs = []
        else:
            self.faqs = []

    def _save_faqs(self):
        """Saves current FAQ list back to the JSON database."""
        try:
            with open(self.faq_file_path, "w", encoding="utf-8") as f:
                json.dump(self.faqs, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error writing to faq.json: {e}")

    def preprocess(self, text):
        """
        Preprocesses raw text queries and FAQ questions.
        Process: Lowercase -> Remove special characters -> Tokenize -> Remove English Stopwords -> Rejoin.
        """
        if not text:
            return ""
        # Lowercase
        text_lower = text.lower()
        # Remove special characters using regex (keep only letters, numbers, and space)
        text_clean = re.sub(r"[^a-zA-Z0-9\s]", "", text_lower)
        # Tokenization
        try:
            tokens = word_tokenize(text_clean)
        except Exception:
            tokens = text_clean.split()
        # Remove stopwords
        filtered_tokens = [w for w in tokens if w not in self.stop_words]
        # Rejoin tokens
        return " ".join(filtered_tokens)

    def _compute_all_embeddings(self):
        """Computes and caches SentenceTransformer embeddings for all current FAQ questions."""
        if not self.faqs:
            self.cached_embeddings = np.empty((0, 384))
            return
        
        # Preprocess each question in the FAQ database
        preprocessed_questions = [self.preprocess(faq["question"]) for faq in self.faqs]
        # Generate and cache embeddings
        self.cached_embeddings = self.model.encode(preprocessed_questions, show_progress_bar=False)

    def get_all_faqs(self):
        """
        Returns the list of all active FAQ entries.
        """
        with self.lock:
            return self.faqs

    def get_answer(self, query, threshold=0.5):
        """
        Calculates similarity of a query against all loaded FAQ entries.
        Returns the closest matching FAQ, or a fallback message if below the threshold.
        """
        with self.lock:
            if not self.faqs or self.cached_embeddings is None or len(self.cached_embeddings) == 0:
                return {
                    "answer": "Sorry, I couldn't find an answer to that question. Please try rephrasing or contact support.",
                    "matched_question": "",
                    "confidence": 0.0,
                    "matched": False
                }

            # Preprocess query and encode
            preprocessed_query = self.preprocess(query)
            query_embedding = self.model.encode([preprocessed_query], show_progress_bar=False)

            # Compute Cosine Similarities
            similarities = cosine_similarity(query_embedding, self.cached_embeddings)[0]
            best_idx = np.argmax(similarities)
            best_score = float(similarities[best_idx])

            if best_score >= threshold:
                matched_faq = self.faqs[best_idx]
                return {
                    "answer": matched_faq["answer"],
                    "matched_question": matched_faq["question"],
                    "confidence": best_score,
                    "matched": True
                }
            else:
                return {
                    "answer": "Sorry, I couldn't find an answer to that question. Please try rephrasing or contact support.",
                    "matched_question": "",
                    "confidence": best_score,
                    "matched": False
                }

    def add_faq(self, question, answer, category="General"):
        """
        Adds a new FAQ entry to the list, updates JSON storage, and re-computes database embeddings.
        """
        with self.lock:
            # Generate unique ID (max ID + 1)
            new_id = max([faq["id"] for faq in self.faqs]) + 1 if self.faqs else 1
            new_entry = {
                "id": new_id,
                "category": category,
                "question": question,
                "answer": answer
            }
            self.faqs.append(new_entry)
            self._save_faqs()
            self._compute_all_embeddings()
            return new_entry

    def update_faq(self, faq_id, question, answer, category="General"):
        """
        Updates an existing FAQ entry, saves to JSON file, and regenerates database embeddings.
        """
        with self.lock:
            found = False
            for faq in self.faqs:
                if faq["id"] == int(faq_id):
                    faq["question"] = question
                    faq["answer"] = answer
                    faq["category"] = category
                    found = True
                    break
            
            if found:
                self._save_faqs()
                self._compute_all_embeddings()
                return True
            return False

    def delete_faq(self, faq_id):
        """
        Removes an FAQ entry by its ID, saves updates to JSON, and regenerates database embeddings.
        """
        with self.lock:
            initial_count = len(self.faqs)
            self.faqs = [faq for faq in self.faqs if faq["id"] != int(faq_id)]
            
            if len(self.faqs) < initial_count:
                self._save_faqs()
                self._compute_all_embeddings()
                return True
            return False

# Module-level singleton instance of the FAQ model
faq_model = FAQModel()
