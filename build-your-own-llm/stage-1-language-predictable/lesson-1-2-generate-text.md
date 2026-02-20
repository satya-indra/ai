# Lesson 1.2: Generate Text and Observe Patterns

> **Even a dumb model that only counts can produce language-like text**

---

## 🎯 What Problem Are We Solving?

**The Problem**: We've proven language has patterns, but can we actually use these patterns to create new text?

**The Real Question**: If we keep picking the most likely next word, will it sound like language or just random nonsense?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine you're telling a story but you have amnesia after every word. 
- You say "The..."
- You forget everything, but you remember that "cat" usually follows "The"
- You say "The cat..."
- You forget again, but you remember "sat" usually follows "cat"
- You say "The cat sat..."

That's exactly what our bigram generator does. It has no memory, no understanding, just statistical patterns.

**The amazing thing**: Even this amnesiac approach produces text that looks surprisingly language-like!

Why? Because language is so structured that even local patterns (word pairs) contain a lot of information.

---

## 💻 What It Looks Like in Code

### Step 1: Basic Text Generation

```python
# text_generator.py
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
```

### Step 2: Add Randomness for Creativity

```python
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
```

### Step 3: Real-World Text Generation

```python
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
```

---

## 📊 The Math Behind It

### Probability Sampling

When we add randomness, we're sampling from a probability distribution:

```
P(next_word = w) = Count(current_word → w) / Σ Count(current_word → any_word)
```

### Temperature Control

Temperature is a way to control the "sharpness" of our probability distribution:

```
P_temp(w) = P(w)^(1/temperature) / Σ P(w)^(1/temperature)
```

- **Temperature < 1**: Makes common words MORE common (sharpening)
- **Temperature > 1**: Makes rare words MORE common (flattening)
- **Temperature = 1**: Normal probabilities

**Intuition**: 
- Low temperature = conservative, sticks to what it knows
- High temperature = creative, tries unusual combinations

---

## 🧪 Try It Yourself

### Exercise 1: Compare Generation Methods

```python
# exercise_generation_comparison.py
def compare_generation_methods():
    # Use your own text
    your_text = """
    [Paste a paragraph of text you like here]
    """
    
    model = build_bigram_model(your_text)
    start_word = "the"
    
    print("=== Comparison of Generation Methods ===")
    
    # Greedy (always most common)
    greedy = generate_text_simple(model, start_word, length=15)
    print(f"Greedy: {greedy}")
    
    # Different temperatures
    for temp in [0.3, 1.0, 1.8]:
        random_gen = generate_text_random(model, start_word, length=15, temperature=temp)
        print(f"Random (temp={temp}): {random_gen}")

compare_generation_methods()
```

### Exercise 2: Find "Stuck" Patterns

```python
def find_loops(model):
    """
    Find words that lead to loops (like "the the the the...")
    """
    loops = []
    
    for word in model:
        # Check if this word often follows itself
        if word in model[word]:
            self_follow_count = model[word][word]
            total_count = sum(model[word].values())
            
            if self_follow_count / total_count > 0.3:  # More than 30% self-following
                loops.append((word, self_follow_count, total_count))
    
    print("Words that might cause loops:")
    for word, self_count, total in sorted(loops, key=lambda x: x[1], reverse=True):
        print(f"'{word}': follows itself {self_count}/{total} times ({self_count/total:.1%})")

# Test this
def test_loops():
    text = "the the the cat cat cat sat sat sat on on on the the the mat mat mat"
    model = build_bigram_model(text)
    find_loops(model)
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "Imagine you're walking through a city but you have no memory. At each intersection, you look at how many times you've gone each way before and pick accordingly. Sometimes you take your favorite path, sometimes you try a new one. That's exactly how our text generator works - it's just walking through word-intersections based on past experience."

If you can explain that, you understand text generation.

---

## 🎯 What We Learned

✅ **Even simple models can generate language-like text**  
✅ **Greedy generation is predictable but repetitive**  
✅ **Randomness adds creativity and variety**  
✅ **Temperature controls creativity vs predictability**  
✅ **Models can get stuck in loops** (a problem we'll solve later)  

---

## 🚀 Next Lesson

Our bigram model works, but it has limitations. In Lesson 1.3, we'll learn **how to measure "how wrong" our predictions are** using cross entropy - the loss function that powers all modern language models.

---

## 📝 Homework

1. **Generate text** from your own text using different temperatures
2. **Find examples** where the generation sounds surprisingly human
3. **Find examples** where it breaks down completely  
4. **Try to explain** why some generations work better than others

**Bonus**: What happens if you start with a word that was never in your training text?
