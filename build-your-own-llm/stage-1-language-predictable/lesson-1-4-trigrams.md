# Lesson 1.4: From Bigrams to Trigrams

> **Sometimes you need to remember more than just the last word**

---

## 🎯 What Problem Are We Solving?

**The Problem**: Our bigram model only remembers the last word. But sometimes you need more context.

**The Real Question**: If I say "The cat sat on the...", does it help to know that the previous words were "The cat"?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine you're trying to complete the sentence: "The ___ sat on the mat"

With bigrams (only knowing the previous word):
- After "The" → you might guess "cat", "dog", "person", "car"...
- After "sat" → you might guess "on", "down", "up"...
- After "on" → you might guess "the", "a", "my"...

But with trigrams (knowing the last two words):
- After "The cat" → you're much more likely to say "sat"
- After "cat sat" → you're much more likely to say "on"
- After "sat on" → you're much more likely to say "the"

**More context = better predictions** (usually).

---

## 💻 What It Looks Like in Code

### Step 1: Build a Trigram Model

```python
# trigram_model.py
import re
from collections import defaultdict, Counter

def build_trigram_model(text):
    """
    Build a model that counts how often each word follows two previous words.
    This is called a "trigram" model (tri = three, gram = unit).
    """
    words = re.findall(r'\w+', text.lower())
    
    # Count word triplets
    trigrams = defaultdict(Counter)
    
    for i in range(len(words) - 2):
        context = (words[i], words[i + 1])  # Two previous words
        next_word = words[i + 2]             # The word that follows
        
        trigrams[context][next_word] += 1
    
    return trigrams

def test_trigram_model():
    # Sample text with clear patterns
    text = """
    The cat sat on the mat. The cat slept on the mat.
    The dog sat on the floor. The dog slept on the floor.
    The cat played with the toy. The dog played with the ball.
    """
    
    model = build_trigram_model(text)
    
    print("=== Trigram Model Analysis ===")
    
    # Look at some trigrams
    contexts_to_check = [
        ("the", "cat"),
        ("the", "dog"), 
        ("cat", "sat"),
        ("dog", "sat"),
        ("sat", "on"),
        ("on", "the")
    ]
    
    for context in contexts_to_check:
        if context in model:
            print(f"After '{context[0]} {context[1]}':")
            for word, count in model[context].most_common():
                print(f"  '{word}': {count} times")
        else:
            print(f"After '{context[0]} {context[1]}': No data")

if __name__ == "__main__":
    test_trigram_model()
```

### Step 2: Compare Bigram vs Trigram Predictions

```python
def compare_bigram_trigram():
    text = """
    The cat sat on the mat. The cat slept on the mat.
    The dog sat on the floor. The dog slept on the floor.
    The cat played with the toy. The dog played with the ball.
    """
    
    # Build both models
    words = re.findall(r'\w+', text.lower())
    
    # Bigram model
    bigrams = defaultdict(Counter)
    for i in range(len(words) - 1):
        bigrams[words[i]][words[i + 1]] += 1
    
    # Trigram model
    trigrams = defaultdict(Counter)
    for i in range(len(words) - 2):
        context = (words[i], words[i + 1])
        trigrams[context][words[i + 2]] += 1
    
    print("=== Bigram vs Trigram Predictions ===")
    
    # Test contexts
    test_contexts = [
        ("the",),      # Bigram: only know "the"
        ("the", "cat"), # Trigram: know "the cat"
        ("cat", "sat"), # Trigram: know "cat sat"
    ]
    
    for context in test_contexts:
        print(f"\nContext: {' '.join(context)}")
        
        if len(context) == 1:
            # Use bigram
            word = context[0]
            if word in bigrams:
                print(f"Bigram prediction: {bigrams[word].most_common(1)[0][0]}")
            else:
                print("Bigram: No prediction")
        
        elif len(context) == 2:
            # Use trigram
            word1, word2 = context
            trigram_context = (word1, word2)
            if trigram_context in trigrams:
                print(f"Trigram prediction: {trigrams[trigram_context].most_common(1)[0][0]}")
            else:
                print("Trigram: No prediction")
                # Fall back to bigram
                if word2 in bigrams:
                    print(f"Bigram fallback: {bigrams[word2].most_common(1)[0][0]}")

compare_bigram_trigram()
```

### Step 3: Hybrid Model (Trigram + Bigram Fallback)

```python
class HybridNGramModel:
    def __init__(self, text):
        self.words = re.findall(r'\w+', text.lower())
        self.bigrams = self._build_bigrams()
        self.trigrams = self._build_trigrams()
    
    def _build_bigrams(self):
        bigrams = defaultdict(Counter)
        for i in range(len(self.words) - 1):
            bigrams[self.words[i]][self.words[i + 1]] += 1
        return bigrams
    
    def _build_trigrams(self):
        trigrams = defaultdict(Counter)
        for i in range(len(self.words) - 2):
            context = (self.words[i], self.words[i + 1])
            trigrams[context][self.words[i + 2]] += 1
        return trigrams
    
    def predict_next(self, context_words):
        """
        Predict next word given 1 or 2 context words.
        Uses trigram if possible, falls back to bigram.
        """
        if len(context_words) == 2:
            # Try trigram first
            context = tuple(context_words)
            if context in self.trigrams:
                return self.trigrams[context].most_common(1)[0][0]
            else:
                # Fall back to bigram with last word
                last_word = context_words[1]
                if last_word in self.bigrams:
                    return self.bigrams[last_word].most_common(1)[0][0]
        
        elif len(context_words) == 1:
            # Use bigram
            word = context_words[0]
            if word in self.bigrams:
                return self.bigrams[word].most_common(1)[0][0]
        
        return None  # No prediction available

def test_hybrid_model():
    text = """
    The cat sat on the mat. The cat slept on the mat.
    The dog sat on the floor. The dog slept on the floor.
    The cat played with the toy. The dog played with the ball.
    """
    
    model = HybridNGramModel(text)
    
    print("=== Hybrid Model Predictions ===")
    
    test_cases = [
        (["the"], "Single word context"),
        (["the", "cat"], "Two word context (seen in training)"),
        (["cat", "slept"], "Two word context (seen in training)"),
        (["the", "bird"], "Two word context (NOT seen in training)"),
        (["bird", "flew"], "Two word context (NOT seen in training)"),
    ]
    
    for context, description in test_cases:
        prediction = model.predict_next(context)
        print(f"{description}: {' '.join(context)} → '{prediction}'")

test_hybrid_model()
```

---

## 📊 The Math Behind It

### The Curse of Dimensionality

When we go from bigrams to trigrams:

**Bigrams**: If you have V words in your vocabulary, you need to store V × V counts
**Trigrams**: You need to store V × V × V counts

For English (~100,000 words):
- Bigrams: 100,000² = 10 billion possible pairs
- Trigrams: 100,000³ = 1 quadrillion possible triplets

**Most of these will never appear in your training data!**

This is called the "curse of dimensionality" - as you add more context, the number of possible combinations explodes exponentially.

### Probability Formulas

**Bigram probability:**
```
P(word_n | word_{n-1}) = Count(word_{n-1}, word_n) / Count(word_{n-1})
```

**Trigram probability:**
```
P(word_n | word_{n-2}, word_{n-1}) = Count(word_{n-2}, word_{n-1}, word_n) / Count(word_{n-2}, word_{n-1})
```

---

## 🧪 Try It Yourself

### Exercise 1: Compare Cross Entropy

```python
# exercise_ngram_comparison.py
def compare_ngram_cross_entropy():
    # Training text
    training_text = """
    The cat sat on the mat. The cat slept on the mat.
    The dog sat on the floor. The dog slept on the floor.
    The cat played with the toy. The dog played with the ball.
    The cat was happy. The dog was happy.
    """
    
    # Test text (similar patterns)
    test_text = "The cat sat on the floor. The dog was happy."
    
    # Build models
    bigram_model = build_bigram_model(training_text)
    trigram_model = build_trigram_model(training_text)
    
    # Calculate cross entropy for bigram
    def bigram_cross_entropy(model, test_text):
        words = re.findall(r'\w+', test_text.lower())
        total_surprise = 0
        count = 0
        
        for i in range(len(words) - 1):
            context_word = words[i]
            actual_word = words[i + 1]
            
            if context_word in model and actual_word in model[context_word]:
                total_count = sum(model[context_word].values())
                prob = model[context_word][actual_word] / total_count
                total_surprise += -math.log(prob)
                count += 1
            else:
                total_surprise += float('inf')
                count += 1
        
        return total_surprise / count
    
    # Calculate cross entropy for trigram
    def trigram_cross_entropy(model, test_text):
        words = re.findall(r'\w+', test_text.lower())
        total_surprise = 0
        count = 0
        
        for i in range(len(words) - 2):
            context = (words[i], words[i + 1])
            actual_word = words[i + 2]
            
            if context in model and actual_word in model[context]:
                total_count = sum(model[context].values())
                prob = model[context][actual_word] / total_count
                total_surprise += -math.log(prob)
                count += 1
            else:
                total_surprise += float('inf')
                count += 1
        
        return total_surprise / count
    
    ce_bigram = bigram_cross_entropy(bigram_model, test_text)
    ce_trigram = trigram_cross_entropy(trigram_model, test_text)
    
    print("=== Cross Entropy Comparison ===")
    print(f"Bigram cross entropy: {ce_bigram:.3f}")
    print(f"Trigram cross entropy: {ce_trigram:.3f}")
    
    if ce_trigram < ce_bigram:
        print("Trigram model is better (lower surprise)")
    else:
        print("Bigram model is better (or trigram has too little data)")

compare_ngram_cross_entropy()
```

### Exercise 2: Find Data Sparsity

```python
def analyze_data_sparsity():
    text = """
    The cat sat on the mat. The cat slept on the mat.
    The dog sat on the floor. The dog slept on the floor.
    """
    
    words = re.findall(r'\w+', text.lower())
    unique_words = set(words)
    
    # Count possible vs actual combinations
    possible_bigrams = len(unique_words) ** 2
    possible_trigrams = len(unique_words) ** 3
    
    actual_bigrams = len(build_bigram_model(text))
    actual_trigrams = len(build_trigram_model(text))
    
    print("=== Data Sparsity Analysis ===")
    print(f"Vocabulary size: {len(unique_words)} words")
    print(f"Possible bigrams: {possible_bigrams:,}")
    print(f"Actual bigrams: {actual_bigrams}")
    print(f"Bigram coverage: {actual_bigrams/possible_bigrams:.2%}")
    
    print(f"\nPossible trigrams: {possible_trigrams:,}")
    print(f"Actual trigrams: {actual_trigrams}")
    print(f"Trigram coverage: {actual_trigrams/possible_trigrams:.2%}")
    
    print("\nThis shows why we need much more data for trigrams!")

analyze_data_sparsity()
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "Imagine you're trying to guess what someone will say next. If you only heard their last word, it's hard. But if you heard their last two words, it's easier. However, remembering two words means you need way more examples to learn patterns. Trigrams are like that - better predictions but need more data."

If you can explain that, you understand the tradeoff.

---

## 🎯 What We Learned

✅ **Trigrams use more context** (2 previous words vs 1)  
✅ **More context usually = better predictions**  
✅ **But more context = exponentially more data needed**  
✅ **We can use hybrid models** (trigram → bigram → fallback)  
✅ **Data sparsity becomes a serious problem** with larger contexts  

---

## 🚀 Next Lesson

We've seen that adding more context helps but requires more data. In Lesson 1.5, we'll **build a complete text generator** that combines everything we've learned and prepares us for the leap to neural networks.

---

## 📝 Homework

1. **Build a trigram model** from your own text
2. **Compare cross entropy** between bigram and trigram models
3. **Try the hybrid approach** with fallback to bigrams
4. **Analyze data sparsity** - how many possible vs actual trigrams do you have?

**Bonus**: What happens when you try 4-grams (four word contexts)? How sparse does the data become?
