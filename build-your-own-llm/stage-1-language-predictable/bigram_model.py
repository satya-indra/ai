# bigram_model.py
# Lesson 1.1: Prove Language Is Structured

import re
from collections import defaultdict, Counter
import json

def build_bigram_model(text):
    """
    Build a model that counts how often each word follows another word.
    This is called a "bigram" model (bi = two, gram = unit).
    """
    
    # Step 1: Clean and split text into words
    words = re.findall(r'\w+', text.lower())
    
    # Step 2: Count word pairs
    bigrams = defaultdict(Counter)
    
    # For each word pair (word[i], word[i+1])
    for i in range(len(words) - 1):
        current_word = words[i]
        next_word = words[i + 1]
        
        # Count how often next_word follows current_word
        bigrams[current_word][next_word] += 1
    
    return bigrams

def predict_next_word(bigram_model, context_word):
    """
    Given a word, predict what comes next.
    Simple: just pick the most common follower.
    """
    
    if context_word in bigram_model:
        # Get all words that followed this word
        followers = bigram_model[context_word]
        
        if followers:
            # Return the most common one
            most_common_word, count = followers.most_common(1)[0]
            return most_common_word
    
    return None  # We've never seen this word before

def test_bigram_model():
    # Simple test text
    text = """
    The cat sat on the mat. The dog sat on the floor. 
    The cat slept on the mat. The dog played on the floor.
    """
    
    model = build_bigram_model(text)
    
    # Let's see what we learned
    print("What follows 'the':")
    for word, count in model['the'].most_common():
        print(f"  {word}: {count} times")
    
    print("\nWhat follows 'sat':")
    for word, count in model['sat'].most_common():
        print(f"  {word}: {count} times")

def test_prediction():
    text = """
    The cat sat on the mat. The dog sat on the floor. 
    The cat slept on the mat. The dog played on the floor.
    """
    
    model = build_bigram_model(text)
    
    # Test predictions
    tests = ["the", "cat", "sat", "on", "mat"]
    
    for word in tests:
        prediction = predict_next_word(model, word)
        print(f"After '{word}' → '{prediction}'")

def build_real_model():
    # Use some real text (you'd normally use a much larger corpus)
    sample_text = """
    In the beginning God created the heavens and the earth. 
    The earth was without form and void, and darkness was over the face of the deep.
    And the Spirit of God was hovering over the face of the waters.
    
    And God said, "Let there be light," and there was light.
    God saw that the light was good, and God separated the light from the darkness.
    God called the light Day, and the darkness he called Night.
    """
    
    model = build_bigram_model(sample_text)
    
    # Explore what we learned
    print("=== Bigram Model Analysis ===")
    
    # Most common word pairs
    all_pairs = []
    for word, followers in model.items():
        for follower, count in followers.items():
            all_pairs.append((word, follower, count))
    
    # Sort by frequency
    all_pairs.sort(key=lambda x: x[2], reverse=True)
    
    print("\nTop 10 most common word pairs:")
    for word1, word2, count in all_pairs[:10]:
        print(f"'{word1}' '{word2}': {count} times")
    
    # What can we predict?
    print("\nPredictions:")
    test_words = ["the", "and", "god", "light", "was"]
    for word in test_words:
        prediction = predict_next_word(model, word)
        print(f"After '{word}' → '{prediction}'")

if __name__ == "__main__":
    test_bigram_model()
    print("\n" + "="*50 + "\n")
    test_prediction()
    print("\n" + "="*50 + "\n")
    build_real_model()
