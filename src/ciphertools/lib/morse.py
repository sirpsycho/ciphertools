"""
Core morse code decoding logic
"""

import sys
import time
from typing import List, Dict, Tuple, Optional
from collections import Counter

import nltk
from nltk import ngrams
from nltk.corpus import words, brown

# Scoring parameters
WORD_FREQ_POWER = 0.45
WORD_FREQ_MULTIPLIER = 10.0
WORD_LENGTH_POWER = 2.0
WORD_COUNT_PENALTY_POWER = 1.8

# Morse code dictionary (lightweight, loaded at import)
MORSE_TO_ASCII = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9',
    '.-.-.-': '.', '--..--': ',', '..--..': '?', '.----.': "'", '-.-.--': '!',
    '-..-.': '/', '-.--.': '(', '-.--.-': ')', '.-...': '&', '---...': ':',
    '-.-.-.': ';', '-...-': '=', '.-.-.': '+', '-....-': '-', '..--.-': '_',
    '.-..-.': '"', '...-..-': '$', '.--.-.': '@'
}

# Reverse mapping for encoding (ASCII to morse)
ASCII_TO_MORSE = {v: k for k, v in MORSE_TO_ASCII.items()}

# Lazy-loaded data structures (only loaded when needed)
_ENGLISH_WORDS: Optional[set] = None
_WORD_FREQ: Optional[Counter] = None
_CHAR_NGRAMS: Optional[Dict] = None
_WORD_BIGRAMS: Optional[Counter] = None
_WORD_TRIGRAMS: Optional[Counter] = None
_WORD_TRIE = None


class TrieNode:
    """Node in a trie data structure"""
    def __init__(self):
        self.children = {}
        self.is_word = False


def _download_nltk_data_if_needed():
    """Download NLTK data if not already present"""
    try:
        # Try to access the data - if it fails, download it
        words.words()
        brown.words()
    except LookupError:
        print("Downloading required NLTK data (one-time setup)...", flush=True)
        nltk.download('words', quiet=True)
        nltk.download('brown', quiet=True)
        print("Download complete!")


def _ensure_nltk_data_loaded():
    """Lazy-load NLTK data structures on first use"""
    global _ENGLISH_WORDS, _WORD_FREQ, _CHAR_NGRAMS, _WORD_BIGRAMS, _WORD_TRIGRAMS, _WORD_TRIE
    
    if _ENGLISH_WORDS is not None:
        return  # Already loaded
    
    # Download NLTK data if needed
    _download_nltk_data_if_needed()
    
    print("Loading NLTK data...", end='', flush=True)
    
    # Load word list and frequencies
    _ENGLISH_WORDS = set(word.lower() for word in words.words())
    _WORD_FREQ = Counter(word.lower() for word in brown.words())
    
    # Build character ngram tables
    brown_text = ''.join(word.lower() for word in brown.words())
    _CHAR_NGRAMS = {
        2: Counter(ngrams(brown_text, 2)),
        3: Counter(ngrams(brown_text, 3)),
        4: Counter(ngrams(brown_text, 4)),
    }
    
    # Build word ngram tables
    brown_words_lower = [w.lower() for w in brown.words()]
    _WORD_BIGRAMS = Counter(ngrams(brown_words_lower, 2))
    _WORD_TRIGRAMS = Counter(ngrams(brown_words_lower, 3))
    
    # Build trie
    _WORD_TRIE = _build_trie(_ENGLISH_WORDS)
    
    print(" done.")


def _build_trie(word_set):
    """Build trie from dictionary words for fast lookup"""
    root = TrieNode()
    for word in word_set:
        node = root
        for char in word.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_word = True
    return root


def find_all_decodings(morse_input: str) -> List[str]:
    """Find all valid morse code decodings by trying all possible splits"""
    def backtrack(start: int, current: List[str]) -> None:
        if start == len(morse_input):
            results.add(''.join(current))
            return
        
        for end in range(start + 1, len(morse_input) + 1):
            morse_char = morse_input[start:end]
            if morse_char in MORSE_TO_ASCII:
                current.append(MORSE_TO_ASCII[morse_char])
                backtrack(end, current)
                current.pop()
    
    results = set()
    backtrack(0, [])
    return sorted(list(results))


def can_segment_into_words(text: str, memo: Dict[str, bool] = None) -> bool:
    """Check if text can be segmented into valid words using trie"""
    _ensure_nltk_data_loaded()
    
    if memo is None:
        memo = {}
    
    text_lower = text.lower()
    if text_lower in memo:
        return memo[text_lower]
    
    if not text_lower:
        return True
    
    node = _WORD_TRIE
    for i, char in enumerate(text_lower):
        if char not in node.children:
            memo[text_lower] = False
            return False
        node = node.children[char]
        
        if node.is_word and can_segment_into_words(text_lower[i+1:], memo):
            memo[text_lower] = True
            return True
    
    if node.is_word:
        memo[text_lower] = True
        return True
    
    memo[text_lower] = False
    return False


def calculate_word_score(word: str) -> float:
    """Calculate score for a single word based on length and frequency"""
    _ensure_nltk_data_loaded()
    
    word_lower = word.lower()
    length_score = len(word) ** WORD_LENGTH_POWER
    freq = _WORD_FREQ.get(word_lower, 1)
    freq_score = (freq ** WORD_FREQ_POWER) * WORD_FREQ_MULTIPLIER
    return length_score + freq_score


def calculate_phrase_bonus(words: List[str]) -> float:
    """Calculate bonus for natural word combinations using word-level ngrams"""
    _ensure_nltk_data_loaded()
    
    if len(words) < 2:
        return 0.0
    
    bonus = 0.0
    words_lower = [w.lower() for w in words]
    
    # Check bigrams
    for i in range(len(words_lower) - 1):
        bigram = tuple(words_lower[i:i+2])
        freq = _WORD_BIGRAMS.get(bigram, 0)
        if freq > 0:
            bonus += (freq ** 0.35) * 10
    
    # Check trigrams
    for i in range(len(words_lower) - 2):
        trigram = tuple(words_lower[i:i+3])
        freq = _WORD_TRIGRAMS.get(trigram, 0)
        if freq > 0:
            bonus += (freq ** 0.35) * 20
    
    return bonus


def segment_into_words(text: str) -> List[Tuple[List[str], float]]:
    """Segment text into valid English words using dynamic programming"""
    _ensure_nltk_data_loaded()
    
    text_lower = text.lower()
    n = len(text_lower)
    
    # dp[i] stores list of (segmentation, score) for text[0:i]
    dp = [[] for _ in range(n + 1)]
    dp[0] = [([], 0.0)]
    
    for i in range(1, n + 1):
        for j in range(i):
            word = text_lower[j:i]
            if word in _ENGLISH_WORDS:
                word_score = calculate_word_score(word)
                for seg, prev_score in dp[j]:
                    new_seg = seg + [text[j:i]]
                    new_score = prev_score + word_score
                    dp[i].append((new_seg, new_score))
    
    # Apply word count penalty and phrase bonus
    if dp[n]:
        results = []
        for seg, score in dp[n]:
            word_count = len(seg)
            phrase_bonus = calculate_phrase_bonus(seg)
            final_score = (score + phrase_bonus) / (word_count ** WORD_COUNT_PENALTY_POWER) if word_count > 0 else 0
            results.append((seg, final_score))
        return sorted(results, key=lambda x: x[1], reverse=True)
    return []


def calculate_ngram_score(text: str) -> float:
    """Calculate ngram score for English-likeness"""
    _ensure_nltk_data_loaded()
    
    text_lower = text.lower()
    if len(text_lower) == 0:
        return 0.0
    
    combined_score = 0.0
    
    # Choose ngram sizes based on text length
    if len(text_lower) <= 3:
        ngram_sizes = [2] if len(text_lower) >= 2 else []
    elif len(text_lower) <= 8:
        ngram_sizes = [2, 3]
    else:
        ngram_sizes = [2, 3, 4]
    
    for n in ngram_sizes:
        if len(text_lower) < n:
            continue
        
        size_score = 0.0
        ngram_count = 0
        
        for i in range(len(text_lower) - n + 1):
            ng = tuple(text_lower[i:i+n])
            freq = _CHAR_NGRAMS[n].get(ng, 0)
            if freq > 0:
                size_score += freq ** 0.3
            ngram_count += 1
        
        if ngram_count > 0:
            weight = n ** 1.2
            combined_score += (size_score / ngram_count) * weight
    
    return combined_score


def rank_translations(translations: List[str]) -> List[Tuple[str, List[str], float]]:
    """Rank translations using frequency-based scoring"""
    _ensure_nltk_data_loaded()
    
    start_time = time.time()
    
    print(f"Filtering {len(translations)} translations...")
    sys.stdout.flush()
    
    # Filter to word-formable translations
    memo = {}
    word_formable = [t for t in translations if can_segment_into_words(t, memo)]
    print(f"Found {len(word_formable)} word-formable translations")
    
    # Ngram pre-scoring
    print(f"Scoring {len(word_formable)} translations...")
    sys.stdout.flush()
    
    ngram_scored = [(t, calculate_ngram_score(t)) for t in word_formable]
    ngram_scored.sort(key=lambda x: x[1], reverse=True)
    
    # Detailed segmentation on top candidates
    top_candidates = min(100000, len(ngram_scored))
    print(f"Segmenting top {top_candidates} candidates...")
    sys.stdout.flush()
    
    ranked = []
    for translation, _ in ngram_scored[:top_candidates]:
        segmentations = segment_into_words(translation)
        if segmentations:
            words, score = segmentations[0]
            ranked.append((translation, words, score))
    
    ranked.sort(key=lambda x: x[2], reverse=True)
    
    total_time = time.time() - start_time
    print(f"Ranked {len(ranked)} translations in {total_time:.1f}s")
    
    return ranked
