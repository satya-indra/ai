# text_generator.py
# Lesson 1.2: Generate Text and Observe Patterns

import random
from collections import defaultdict, Counter
import re

# Reuse our bigram model from Lesson 1.1
def build_bigram_model(text):
    words = re.findall(r'\w+', text.lower())
    bigrams = defaultdict(Counter)
    
    for i in range(len(words) - 1):
        bigrams[words[i]][words[i + 1]] += 1
    
    return bigrams

def generate_text_simple(bigram_model, start_word, length=20):
    """
    Generate text by always picking the most common next word.
    This is called "greedy" generation.
    """
    current_word = start_word
    generated_text = [current_word]
    
    for _ in range(length):
        if current_word in bigram_model:
            # Pick the most common follower
            next_word = bigram_model[current_word].most_common(1)[0][0]
            generated_text.append(next_word)
            current_word = next_word
        else:
            # We've hit a dead end - this word has no followers
            break
    
    return ' '.join(generated_text)

def generate_text_random(bigram_model, start_word, length=20, temperature=1.0):
    """
    Generate text with some randomness.
    Temperature controls how creative vs predictable we are.
    - Low temperature (0.1): Very predictable, always picks common words
    - High temperature (2.0): Very creative, picks rare words
    - Temperature = 1.0: Normal randomness based on frequency
    """
    current_word = start_word
    generated_text = [current_word]
    
    for _ in range(length):
        if current_word in bigram_model:
            followers = bigram_model[current_word]
            
            # Convert counts to probabilities
            total_count = sum(followers.values())
            probabilities = {word: count/total_count for word, count in followers.items()}
            
            # Apply temperature - this is a simple way to control randomness
            if temperature != 1.0:
                # Raise probabilities to 1/temperature power
                probabilities = {word: prob**(1/temperature) for word, prob in probabilities.items()}
                # Renormalize
                total = sum(probabilities.values())
                probabilities = {word: prob/total for word, prob in probabilities.items()}
            
            # Pick based on these probabilities
            words = list(probabilities.keys())
            probs = list(probabilities.values())
            next_word = random.choices(words, weights=probs)[0]
            
            generated_text.append(next_word)
            current_word = next_word
        else:
            break
    
    return ' '.join(generated_text)

def test_simple_generation():
    # Sample text about cats and dogs
    text = """
    The cat sat on the mat. The cat slept on the mat. 
    The cat played with the toy. The dog sat on the floor.
    The dog slept on the floor. The dog played with the ball.
    The cat was hungry. The dog was thirsty. The cat ate the food.
    The dog drank the water. The cat was happy. The dog was happy.
    """
    
    model = build_bigram_model(text)
    
    # Generate from different starting points
    print("=== Simple (Greedy) Generation ===")
    
    starts = ["the", "cat", "dog", "sat", "on"]
    for start in starts:
        generated = generate_text_simple(model, start, length=10)
        print(f"From '{start}': {generated}")

def test_random_generation():
    text = """
    The cat sat on the mat. The cat slept on the mat. 
    The cat played with the toy. The dog sat on the floor.
    The dog slept on the floor. The dog played with the ball.
    The cat was hungry. The dog was thirsty. The cat ate the food.
    The dog drank the water. The cat was happy. The dog was happy.
    """
    
    model = build_bigram_model(text)
    
    print("\n=== Random Generation with Different Temperatures ===")
    
    start_word = "the"
    
    # Try different temperatures
    temperatures = [0.1, 0.5, 1.0, 1.5, 2.0]
    
    for temp in temperatures:
        generated = generate_text_random(model, start_word, length=10, temperature=temp)
        print(f"Temperature {temp}: {generated}")

def generate_from_real_text():
    # Use a larger, more interesting text
    sample_text = """
    It was the best of times, it was the worst of times, it was the age of wisdom, 
    it was the age of foolishness, it was the epoch of belief, it was the epoch of 
    incredulity, it was the season of Light, it was the season of Darkness, it was 
    the spring of hope, it was the winter of despair, we had everything before us, 
    we had nothing before us, we were all going direct to Heaven, we were all going 
    direct the other way – in short, the period was so far like the present period, 
    that some of its noisiest authorities insisted on its being received, for good 
    or for evil, in the superlative degree of comparison only.
    """
    
    model = build_bigram_model(sample_text)
    
    print("=== Generation from Real Literature ===")
    
    # Generate multiple samples
    for i in range(5):
        generated = generate_text_random(model, "it", length=15, temperature=1.0)
        print(f"Sample {i+1}: {generated}")
    
    # Let's see what the model learned
    print("\n=== What the Model Learned ===")
    
    # Most common word pairs
    all_pairs = []
    for word, followers in model.items():
        for follower, count in followers.items():
            if count >= 2:  # Only show pairs that appear at least twice
                all_pairs.append((word, follower, count))
    
    all_pairs.sort(key=lambda x: x[2], reverse=True)
    
    print("Most common word pairs:")
    for word1, word2, count in all_pairs[:10]:
        print(f"'{word1}' '{word2}': {count} times")

if __name__ == "__main__":
    test_simple_generation()
    test_random_generation()
    generate_from_real_text()
