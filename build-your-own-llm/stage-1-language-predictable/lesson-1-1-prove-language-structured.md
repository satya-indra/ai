# Lesson 1.1: Prove Language Is Structured

> **If I say "The cat sat on the..." you don't consider "Tuesday" as the next word**

---

## 🎯 What Problem Are We Solving?

**The Problem**: Language seems creative and unpredictable. How can a machine possibly learn it?

**The Real Question**: Is language actually random, or does it have hidden patterns we can count?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine I say: "The cat sat on the..."

Your brain doesn't consider every word in English. You immediately think:
- mat
- floor  
- couch
- table

You DON'T think:
- Tuesday
- algebra
- democracy
- purple

**Why?** Because language has rules. Not grammar rules necessarily, but statistical rules. Some words follow others more often.

**This is the entire secret of language models.** They're just very good at counting which words follow which other words.

If language were truly random, GPT would be impossible. The fact that you can predict what comes next proves language has structure.

---

## 💻 What It Looks Like in Code

### Step 1: Count Word Pairs

```python
# bigram_model.py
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

if __name__ == "__main__":
    test_bigram_model()
```

**What this does:**
- Takes text and breaks it into words
- Counts every pair of consecutive words
- Tells us "how often does word B follow word A?"

### Step 2: Predict Next Word

```python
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
```

### Step 3: Real-World Example

```python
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
    build_real_model()
```

---

## 📊 The Math Behind It

### It's Just Counting

The math is literally just:

```
P(word B | word A) = Count(A followed by B) / Count(A appears)
```

That's it. That's the entire formula.

**Example:**
- "the" appears 10 times in our text
- "the cat" appears 3 times
- "the dog" appears 2 times
- "the light" appears 1 time

So:
- P("cat" | "the") = 3/10 = 30%
- P("dog" | "the") = 2/10 = 20%  
- P("light" | "the") = 1/10 = 10%

**This is probability.** That's all we're doing.

### Why This Works

Language works because:
1. **Certain words cluster together** ("the cat", "the dog")
2. **Some combinations are impossible** ("the Tuesday", "cat purple")
3. **Patterns repeat across different contexts**

Your brain learns these patterns automatically. We're just teaching a computer to count them explicitly.

---

## 🧪 Try It Yourself

### Exercise 1: Build Your Own Bigram Model

```python
# exercise_1.py
def your_bigram_model():
    # Use any text you want - news article, book, song lyrics
    your_text = """
    [Paste your text here]
    """
    
    # Build the model
    model = build_bigram_model(your_text)
    
    # Explore what it learned
    print("Words that follow 'the':")
    if 'the' in model:
        for word, count in model['the'].most_common(5):
            print(f"  {word}: {count} times")
    
    # Make some predictions
    print("\nSome predictions:")
    for word in ['the', 'and', 'was', 'he']:
        prediction = predict_next_word(model, word)
        print(f"After '{word}' → '{prediction}'")

your_bigram_model()
```

### Exercise 2: Find Interesting Patterns

```python
def find_patterns(model):
    # Find the most predictable words
    most_predictable = []
    
    for word, followers in model.items():
        if len(followers) == 1:  # Only ever followed by one word
            next_word, count = list(followers.items())[0]
            if count >= 2:  # At least twice
                most_predictable.append((word, next_word, count))
    
    print("Most predictable word pairs:")
    for word1, word2, count in sorted(most_predictable, key=lambda x: x[2], reverse=True)[:10]:
        print(f"'{word1}' is always followed by '{word2}' ({count} times)")
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "You know how when someone says 'The cat sat on the...' you can probably guess they'll say 'mat' or 'floor' next? That's because you've heard those phrases before. A bigram model just counts how many times each phrase appears, then guesses the most common one. That's literally all language models do - just with way more counting."

If you can explain that, you understand the core concept.

---

## 🎯 What We Learned

✅ **Language has statistical patterns** - we proved it by counting  
✅ **Bigram models capture simple relationships** - word A → word B  
✅ **Prediction is just choosing the most common follower**  
✅ **The math is simple probability** - count(A→B) / count(A)  
✅ **Even dumb models can predict better than random**  

---

## 🚀 Next Lesson

Now that we've proven language is predictable, let's use this to **generate actual text** in Lesson 1.2. You'll be surprised how language-like even this simple model sounds.

---

## 📝 Homework

1. **Build a bigram model** from any text you choose
2. **Find the most predictable word pairs** in your text
3. **Try predicting** from different starting words
4. **Explain to someone** why this works using the 15-year-old test

**Bonus**: What happens when you try to predict from words you've never seen before?
