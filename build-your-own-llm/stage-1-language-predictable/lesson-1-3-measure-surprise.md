# Lesson 1.3: Measure Surprise (Cross Entropy)

> **"How surprised was I?" - The single concept that powers all language models**

---

## 🎯 What Problem Are We Solving?

**The Problem**: Our bigram model generates text, but how do we know if it's any good? How do we measure "wrongness"?

**The Real Question**: If I predict "mat" but the actual word is "cat", how wrong was I? What if I predicted "cat" but it was "mat"? Are these equally wrong?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine you're predicting the weather:
- I say "Tomorrow will be sunny" and it is sunny → **Not surprised at all**
- I say "Tomorrow will snow" in July and it snows → **Very surprised**
- I say "Tomorrow will be a tornado" and it happens → **Extremely surprised**

**Cross entropy is just a way to measure surprise mathematically.**

If I predict:
- "mat": 70% probability
- "table": 20% probability  
- "dog": 10% probability

And the actual word is "mat":
- I assigned high probability (70%) to what actually happened → **Low surprise**
- Good prediction → **Low cross entropy**

If the actual word is "dog":
- I assigned low probability (10%) to what actually happened → **High surprise**
- Bad prediction → **High cross entropy**

**This is the entire loss function for language models.** They just try to be less surprised.

---

## 💻 What It Looks Like in Code

### Step 1: Simple Surprise Calculation

```python
# surprise_calculator.py
import math

def calculate_surprise(predicted_probability, actual_word_occurred=True):
    """
    Calculate how surprised we were.
    
    If actual_word_occurred=True:
        Low probability = high surprise
        High probability = low surprise
    
    If actual_word_occurred=False:
        Low probability = low surprise (we were right to think it wouldn't happen)
        High probability = high surprise (we thought it would happen but it didn't)
    """
    if actual_word_occurred:
        # We predicted this would happen
        if predicted_probability == 0:
            return float('inf')  # Infinitely surprised - impossible event happened
        return -math.log(predicted_probability)
    else:
        # We predicted this would NOT happen
        if predicted_probability == 1:
            return float('inf')  # Infinitely surprised - certain event didn't happen
        return -math.log(1 - predicted_probability)

def test_basic_surprise():
    print("=== Basic Surprise Examples ===")
    
    # Example 1: We predicted "mat" with 70% probability, and it was "mat"
    surprise_1 = calculate_surprise(0.7, True)
    print(f"Predicted 70%, it happened: Surprise = {surprise_1:.3f}")
    
    # Example 2: We predicted "dog" with 10% probability, and it was "dog"
    surprise_2 = calculate_surprise(0.1, True)
    print(f"Predicted 10%, it happened: Surprise = {surprise_2:.3f}")
    
    # Example 3: We predicted "mat" with 70% probability, but it was "cat"
    surprise_3 = calculate_surprise(0.7, False)  # We were wrong about "mat"
    print(f"Predicted 70%, it didn't happen: Surprise = {surprise_3:.3f}")
    
    print("\nKey insight: Lower probability = higher surprise when it happens")
```

### Step 2: Cross Entropy for Multiple Predictions

```python
def calculate_cross_entropy(predictions, actual_words):
    """
    Calculate average surprise across multiple predictions.
    
    predictions: List of dictionaries, each mapping words to probabilities
    actual_words: List of the actual words that occurred
    """
    total_surprise = 0
    count = 0
    
    for pred_dict, actual_word in zip(predictions, actual_words):
        if actual_word in pred_dict:
            prob = pred_dict[actual_word]
            if prob > 0:
                surprise = -math.log(prob)
                total_surprise += surprise
                count += 1
            else:
                # We assigned zero probability to something that happened
                total_surprise += float('inf')
                count += 1
        else:
            # We didn't even consider this word
            total_surprise += float('inf')
            count += 1
    
    return total_surprise / count if count > 0 else float('inf')

def test_cross_entropy():
    print("\n=== Cross Entropy Examples ===")
    
    # Scenario 1: Good predictions
    predictions_1 = [
        {"the": 0.8, "a": 0.2},           # actual: "the"
        {"cat": 0.7, "dog": 0.3},        # actual: "cat"  
        {"sat": 0.9, "stood": 0.1},      # actual: "sat"
    ]
    actual_1 = ["the", "cat", "sat"]
    
    ce_1 = calculate_cross_entropy(predictions_1, actual_1)
    print(f"Good predictions: Cross entropy = {ce_1:.3f}")
    
    # Scenario 2: Bad predictions
    predictions_2 = [
        {"zebra": 0.5, "giraffe": 0.5},  # actual: "the" (not even in predictions!)
        {"car": 0.6, "truck": 0.4},       # actual: "cat" (not in predictions!)
        {"flew": 0.8, "ran": 0.2},       # actual: "sat" (not in predictions!)
    ]
    actual_2 = ["the", "cat", "sat"]
    
    ce_2 = calculate_cross_entropy(predictions_2, actual_2)
    print(f"Bad predictions: Cross entropy = {ce_2:.3f}")
    
    print("\nKey insight: Lower cross entropy = better predictions")
```

### Step 3: Cross Entropy for Our Bigram Model

```python
from collections import defaultdict, Counter
import re

def build_bigram_model(text):
    words = re.findall(r'\w+', text.lower())
    bigrams = defaultdict(Counter)
    
    for i in range(len(words) - 1):
        bigrams[words[i]][words[i + 1]] += 1
    
    return bigrams

def get_probabilities_from_bigrams(bigram_model, context_word):
    """
    Convert bigram counts to probabilities for a given context word.
    """
    if context_word not in bigram_model:
        return {}
    
    followers = bigram_model[context_word]
    total_count = sum(followers.values())
    
    probabilities = {}
    for word, count in followers.items():
        probabilities[word] = count / total_count
    
    return probabilities

def evaluate_bigram_model(training_text, test_text):
    """
    Evaluate how good our bigram model is using cross entropy.
    """
    # Train model
    model = build_bigram_model(training_text)
    
    # Get test data
    test_words = re.findall(r'\w+', test_text.lower())
    
    # Collect predictions and actuals
    predictions = []
    actuals = []
    
    for i in range(len(test_words) - 1):
        context_word = test_words[i]
        actual_next_word = test_words[i + 1]
        
        # Get our model's predictions
        probs = get_probabilities_from_bigrams(model, context_word)
        predictions.append(probs)
        actuals.append(actual_next_word)
    
    # Calculate cross entropy
    ce = calculate_cross_entropy(predictions, actuals)
    
    return ce

def test_bigram_evaluation():
    # Training text
    training_text = """
    The cat sat on the mat. The cat slept on the mat. 
    The cat played with the toy. The dog sat on the floor.
    The dog slept on the floor. The dog played with the ball.
    """
    
    # Test text (similar patterns)
    test_text_1 = "The cat sat on the floor. The dog played with the toy."
    
    # Test text (different patterns)
    test_text_2 = "The bird flew through the sky. The fish swam in the ocean."
    
    ce_1 = evaluate_bigram_model(training_text, test_text_1)
    ce_2 = evaluate_bigram_model(training_text, test_text_2)
    
    print("=== Bigram Model Evaluation ===")
    print(f"Cross entropy on similar text: {ce_1:.3f}")
    print(f"Cross entropy on different text: {ce_2:.3f}")
    
    print("\nInterpretation:")
    print("- Lower cross entropy means better predictions")
    print("- Model does better on text similar to training data")
    print("- Higher cross entropy on unfamiliar patterns")

if __name__ == "__main__":
    test_basic_surprise()
    test_cross_entropy()
    test_bigram_evaluation()
```

---

## 📊 The Math Behind It

### Cross Entropy Formula

For a single prediction:
```
Surprise = -log(P(actual_word))
```

For multiple predictions (average):
```
Cross Entropy = -(1/N) * Σ log(P(actual_word_i))
```

### Why Logarithm?

The logarithm turns multiplication into addition and gives us nice properties:
- log(1) = 0 (no surprise when we're certain and right)
- log(0.5) = -0.693 (moderate surprise)
- log(0.1) = -2.302 (high surprise)
- log(0) = -∞ (infinite surprise when impossible happens)

### Intuitive Understanding

| Your Confidence | What Happens | Your Surprise |
|------------------|--------------|---------------|
| 90% it's "cat" | It's "cat" | Low (0.105) |
| 90% it's "cat" | It's "dog" | High (2.303) |
| 10% it's "cat" | It's "cat" | Very High (2.303) |
| 10% it's "cat" | It's "dog" | Low (0.105) |

**Key insight**: Cross entropy rewards high confidence when you're right, penalizes it heavily when you're wrong.

---

## 🧪 Try It Yourself

### Exercise 1: Compare Different Models

```python
# exercise_model_comparison.py
def compare_models():
    # Same training data for both models
    training_text = "the cat sat the dog sat the cat slept the dog slept"
    
    # Test data
    test_text = "the cat sat the dog slept"
    
    # Model 1: Simple bigram
    ce_bigram = evaluate_bigram_model(training_text, test_text)
    
    # Model 2: "Uniform" model (predicts all words equally)
    def uniform_model_cross_entropy(test_text):
        words = re.findall(r'\w+', test_text.lower())
        unique_words = set(words)
        uniform_prob = 1.0 / len(unique_words)
        
        total_surprise = 0
        for word in words:
            total_surprise += -math.log(uniform_prob)
        
        return total_surprise / len(words)
    
    ce_uniform = uniform_model_cross_entropy(test_text)
    
    print("=== Model Comparison ===")
    print(f"Bigram model cross entropy: {ce_bigram:.3f}")
    print(f"Uniform model cross entropy: {ce_uniform:.3f}")
    print(f"Bigram is {ce_uniform/ce_bigram:.1f}x better!")

compare_models()
```

### Exercise 2: Find Most Surprising Predictions

```python
def find_surprising_predictions(model, test_text):
    """
    Find the predictions that surprised our model the most.
    """
    test_words = re.findall(r'\w+', test_text.lower())
    
    surprises = []
    
    for i in range(len(test_words) - 1):
        context_word = test_words[i]
        actual_word = test_words[i + 1]
        
        probs = get_probabilities_from_bigrams(model, context_word)
        
        if actual_word in probs:
            surprise = -math.log(probs[actual_word])
            surprises.append((context_word, actual_word, probs[actual_word], surprise))
        else:
            surprises.append((context_word, actual_word, 0.0, float('inf')))
    
    # Sort by surprise (highest first)
    surprises.sort(key=lambda x: x[3], reverse=True)
    
    print("Most Surprising Predictions:")
    for context, actual, prob, surprise in surprises[:5]:
        if surprise == float('inf'):
            print(f"'{context}' → '{actual}': NEVER seen this (infinite surprise)")
        else:
            print(f"'{context}' → '{actual}': {prob:.3f} probability, {surprise:.3f} surprise")

# Test this
def test_surprising():
    training_text = "the cat sat on the mat the dog sat on the floor"
    test_text = "the bird sat on the ceiling"  # Unfamiliar words
    model = build_bigram_model(training_text)
    find_surprising_predictions(model, test_text)
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "Imagine you're guessing what's in a wrapped gift. If you guess 'toy' and you're 90% sure, then it actually is a toy, you're not surprised. But if you guessed 'car' and it's a toy, you're very surprised. Cross entropy is just a way to measure how surprised you are on average. Language models try to be less surprised."

If you can explain that, you understand cross entropy.

---

## 🎯 What We Learned

✅ **Cross entropy measures surprise** - lower is better  
✅ **High confidence + wrong = very high surprise**  
✅ **Low confidence + right = moderate surprise**  
✅ **We can evaluate models numerically** instead of just "looks good"  
✅ **This single concept powers all modern language model training**  

---

## 🚀 Next Lesson

Now we can measure how good our model is! In Lesson 1.4, we'll **extend from bigrams to trigrams** to see if more context helps reduce our surprise (cross entropy).

---

## 📝 Homework

1. **Calculate cross entropy** for your own bigram model on test data
2. **Find the most surprising predictions** your model makes
3. **Compare your model** to a random-guessing model
4. **Explain to someone** why cross entropy is better than just "accuracy"

**Bonus**: What happens to cross entropy when your model never predicts a word that actually occurs?
