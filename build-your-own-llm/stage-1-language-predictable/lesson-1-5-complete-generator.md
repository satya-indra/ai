# Lesson 1.5: Build a Complete Text Generator

> **Combine everything into a working system and prepare for the neural leap**

---

## 🎯 What Problem Are We Solving?

**The Problem**: We have all the pieces - bigrams, trigrams, cross entropy, generation. How do we combine them into a complete, usable text generator?

**The Real Question**: Can we build a system that feels like it "understands" language, even though it's just counting patterns?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine you're building a robot that tells stories. You give it:
1. **Memory** of what words usually follow others (bigrams/trigrams)
2. **Creativity control** (temperature knob)
3. **Quality measurement** (cross entropy)
4. **Fallback plans** (when it gets stuck)

The robot doesn't understand stories - it just knows patterns. But by combining these simple tools, it can produce surprisingly coherent text.

**This is exactly what we'll build - a complete text generation system.**

---

## 💻 What It Looks Like in Code

### Step 1: The Complete Generator Class

```python
# complete_generator.py
import re
import random
import math
from collections import defaultdict, Counter

class CompleteTextGenerator:
    def __init__(self, text, n=2, fallback=True):
        """
        Complete text generator with multiple features.
        
        Args:
            text: Training text
            n: n-gram size (2 for bigram, 3 for trigram)
            fallback: Whether to fall back to smaller n-grams
        """
        self.text = text
        self.n = n
        self.fallback = fallback
        self.words = re.findall(r'\w+', text.lower())
        self.models = self._build_all_models()
        self.vocab = set(self.words)
    
    def _build_all_models(self):
        """Build n-gram models from 1-gram up to n-gram."""
        models = {}
        
        # Build models for each size from 1 to n
        for size in range(1, self.n + 1):
            model = defaultdict(Counter)
            
            for i in range(len(self.words) - size + 1):
                context = tuple(self.words[i:i+size-1]) if size > 1 else ()
                next_word = self.words[i + size - 1] if size > 1 else self.words[i]
                
                if size == 1:
                    # Unigram: just count individual words
                    model[()][next_word] += 1
                else:
                    model[context][next_word] += 1
            
            models[size] = model
        
        return models
    
    def get_probabilities(self, context):
        """Get probability distribution for next word given context."""
        context_tuple = tuple(context.split()) if isinstance(context, str) else tuple(context)
        
        # Try models from largest to smallest
        for size in range(self.n, 0, -1):
            if size == 1:
                model_context = ()
            else:
                # Take the last (size-1) words from context
                model_context = context_tuple[-(size-1):] if len(context_tuple) >= size-1 else context_tuple
            
            if model_context in self.models[size]:
                followers = self.models[size][model_context]
                total = sum(followers.values())
                return {word: count/total for word, count in followers.items()}
        
        return {}  # No data for this context
    
    def generate_word(self, context, temperature=1.0, top_k=None):
        """Generate next word given context."""
        probabilities = self.get_probabilities(context)
        
        if not probabilities:
            # No data - random word from vocabulary
            return random.choice(list(self.vocab))
        
        # Apply temperature
        if temperature != 1.0:
            probabilities = {word: prob**(1/temperature) for word, prob in probabilities.items()}
            total = sum(probabilities.values())
            probabilities = {word: prob/total for word, prob in probabilities.items()}
        
        # Apply top-k filtering (keep only k most likely words)
        if top_k and top_k < len(probabilities):
            sorted_probs = sorted(probabilities.items(), key=lambda x: x[1], reverse=True)
            probabilities = dict(sorted_probs[:top_k])
            # Renormalize
            total = sum(probabilities.values())
            probabilities = {word: prob/total for word, prob in probabilities.items()}
        
        # Sample from distribution
        words = list(probabilities.keys())
        probs = list(probabilities.values())
        return random.choices(words, weights=probs)[0]
    
    def generate_text(self, start_text, length=50, temperature=1.0, top_k=None):
        """Generate text of specified length."""
        if isinstance(start_text, str):
            context_words = start_text.split()
        else:
            context_words = list(start_text)
        
        generated = context_words.copy()
        
        for _ in range(length):
            # Use last n-1 words as context (or fewer if we don't have enough yet)
            context = context_words[-(self.n-1):] if len(context_words) >= self.n-1 else context_words
            
            next_word = self.generate_word(context, temperature, top_k)
            generated.append(next_word)
            context_words.append(next_word)
        
        return ' '.join(generated)
    
    def calculate_cross_entropy(self, test_text):
        """Calculate cross entropy on test text."""
        test_words = re.findall(r'\w+', test_text.lower())
        total_surprise = 0
        count = 0
        
        for i in range(len(test_words) - self.n + 1):
            if self.n == 1:
                context = ()
                actual_word = test_words[i]
            else:
                context = tuple(test_words[i:i+self.n-1])
                actual_word = test_words[i + self.n - 1]
            
            probabilities = self.get_probabilities(context)
            
            if actual_word in probabilities and probabilities[actual_word] > 0:
                surprise = -math.log(probabilities[actual_word])
                total_surprise += surprise
                count += 1
            else:
                total_surprise += float('inf')
                count += 1
        
        return total_surprise / count if count > 0 else float('inf')
    
    def analyze_model(self):
        """Analyze the trained model."""
        print(f"=== Model Analysis (n={self.n}) ===")
        print(f"Vocabulary size: {len(self.vocab)}")
        print(f"Training words: {len(self.words)}")
        
        for size in range(1, self.n + 1):
            model = self.models[size]
            total_combinations = len(self.vocab) ** size
            actual_combinations = len(model)
            coverage = actual_combinations / total_combinations
            
            print(f"\n{size}-gram coverage:")
            print(f"  Possible combinations: {total_combinations:,}")
            print(f"  Actual combinations: {actual_combinations:,}")
            print(f"  Coverage: {coverage:.4%}")
```

### Step 2: Advanced Generation Features

```python
def advanced_generation_demo():
    # Training text
    training_text = """
    The cat sat on the mat. The cat slept on the mat. The cat played with the toy.
    The dog sat on the floor. The dog slept on the floor. The dog played with the ball.
    The cat was happy. The dog was happy. The cat ran around the room.
    The dog chased the cat. The cat climbed the tree. The dog barked loudly.
    The cat purred softly. The dog wagged its tail. The cat was hungry.
    The dog was thirsty. The cat ate the food. The dog drank the water.
    """
    
    # Create generator
    generator = CompleteTextGenerator(training_text, n=3)
    
    # Analyze the model
    generator.analyze_model()
    
    print("\n=== Advanced Generation Examples ===")
    
    # Different temperatures
    start_text = "the cat"
    temperatures = [0.2, 0.8, 1.5, 2.0]
    
    for temp in temperatures:
        generated = generator.generate_text(start_text, length=15, temperature=temp)
        print(f"Temperature {temp}: {generated}")
    
    # Top-k filtering
    print("\n=== Top-K Filtering ===")
    for k in [1, 3, 5, 10]:
        generated = generator.generate_text(start_text, length=15, temperature=1.0, top_k=k)
        print(f"Top-{k}: {generated}")
    
    # Different starting points
    print("\n=== Different Starting Points ===")
    starts = ["the cat", "the dog", "the cat sat", "the dog played"]
    for start in starts:
        generated = generator.generate_text(start, length=12, temperature=0.8)
        print(f"From '{start}': {generated}")

advanced_generation_demo()
```

### Step 3: Model Comparison and Evaluation

```python
def compare_models_comprehensive():
    training_text = """
    The cat sat on the mat. The cat slept on the mat. The cat played with the toy.
    The dog sat on the floor. The dog slept on the floor. The dog played with the ball.
    The cat was happy. The dog was happy. The cat ran around the room.
    The dog chased the cat. The cat climbed the tree. The dog barked loudly.
    """
    
    # Test text
    test_text = "The cat sat on the floor. The dog was happy."
    
    # Create different models
    models = {
        'Bigram': CompleteTextGenerator(training_text, n=2),
        'Trigram': CompleteTextGenerator(training_text, n=3),
        '4-gram': CompleteTextGenerator(training_text, n=4)
    }
    
    print("=== Model Comparison ===")
    
    # Compare cross entropy
    print("\nCross Entropy (lower is better):")
    for name, model in models.items():
        ce = model.calculate_cross_entropy(test_text)
        print(f"{name}: {ce:.3f}")
    
    # Compare generation quality
    print("\nGeneration Quality:")
    start_text = "the cat"
    
    for name, model in models.items():
        print(f"\n{name} generation:")
        for temp in [0.5, 1.0, 1.5]:
            generated = model.generate_text(start_text, length=10, temperature=temp)
            print(f"  Temp {temp}: {generated}")

compare_models_comprehensive()
```

---

## 📊 The Math Behind It

### Temperature and Top-K Sampling

**Temperature** controls the "sharpness" of our probability distribution:

```
P_temp(w) = exp(log(P(w)) / temperature) / Σ exp(log(P(w')) / temperature)
```

- **Low temperature** (< 1): Makes high-probability words more likely
- **High temperature** (> 1): Makes low-probability words more likely
- **Temperature = 1**: No change to original probabilities

**Top-K sampling** restricts our choices to the K most likely words:

```
If top_k = 5:
   Keep only 5 most probable words
   Set all other probabilities to 0
   Renormalize so probabilities sum to 1
```

### Why These Techniques Matter

- **Temperature**: Controls creativity vs coherence tradeoff
- **Top-K**: Prevents the model from choosing extremely unlikely words
- **Both together**: Give us fine control over generation quality

---

## 🧪 Try It Yourself

### Exercise 1: Optimize Generation Parameters

```python
# exercise_optimization.py
def find_best_parameters():
    training_text = """
    The cat sat on the mat. The cat slept on the mat. The cat played with the toy.
    The dog sat on the floor. The dog slept on the floor. The dog played with the ball.
    """
    
    generator = CompleteTextGenerator(training_text, n=3)
    
    # Test different parameter combinations
    temperatures = [0.3, 0.7, 1.0, 1.3]
    top_ks = [None, 3, 5, 10]
    
    print("=== Parameter Optimization ===")
    print("Testing different temperature and top-k combinations:")
    
    best_params = None
    best_score = float('inf')
    
    for temp in temperatures:
        for k in top_ks:
            # Generate multiple samples and score them
            scores = []
            for _ in range(5):
                generated = generator.generate_text("the cat", length=10, temperature=temp, top_k=k)
                # Simple scoring: lower cross entropy on our own text = better
                score = generator.calculate_cross_entropy(generated)
                scores.append(score)
            
            avg_score = sum(scores) / len(scores)
            
            print(f"Temp={temp}, Top-K={k}: Avg Score={avg_score:.3f}")
            
            if avg_score < best_score:
                best_score = avg_score
                best_params = (temp, k)
    
    print(f"\nBest parameters: Temperature={best_params[0]}, Top-K={best_params[1]}")
    
    # Show example with best parameters
    best_generated = generator.generate_text("the cat", length=15, 
                                           temperature=best_params[0], 
                                           top_k=best_params[1])
    print(f"Best generation: {best_generated}")

find_best_parameters()
```

### Exercise 2: Create a "Creative Story Generator"

```python
def creative_story_generator():
    # Use a larger, more interesting text
    story_text = """
    Once upon a time there was a little princess who loved to explore the forest.
    The princess had long golden hair and bright blue eyes. Every morning she would 
    wake up early and venture into the woods behind the castle. One day she discovered 
    a hidden path she had never seen before. The path was covered with beautiful 
    flowers and led to a small cottage. An old woman with kind eyes lived in the cottage.
    The woman invited the princess inside for tea and cookies. They talked for hours 
    about magical creatures and secret places in the forest. The princess learned that 
    the cottage was actually enchanted and could move to different locations. From that 
    day forward, the princess and the old woman became the best of friends and had 
    many adventures together in the magical forest.
    """
    
    generator = CompleteTextGenerator(story_text, n=3)
    
    print("=== Creative Story Generator ===")
    
    # Generate different types of stories
    story_starts = [
        "once upon a time",
        "the princess discovered",
        "in the magical forest",
        "the old woman"
    ]
    
    for start in story_starts:
        # Creative mode (higher temperature)
        creative = generator.generate_text(start, length=20, temperature=1.2, top_k=8)
        print(f"\nCreative story from '{start}':")
        print(creative)
        
        # Coherent mode (lower temperature)
        coherent = generator.generate_text(start, length=20, temperature=0.7, top_k=5)
        print(f"\nCoherent story from '{start}':")
        print(coherent)
        print("-" * 50)

creative_story_generator()
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "We built a smart storyteller that remembers patterns from stories it has read. It can be creative (wild imagination) or coherent (sticks to what makes sense). We give it knobs to control how creative vs sensible it wants to be. It doesn't understand stories - it just knows what words usually follow other words."

If you can explain that, you understand the complete generator.

---

## 🎯 What We Learned

✅ **Complete text generation system** with multiple n-gram models  
✅ **Temperature control** for creativity vs coherence  
✅ **Top-K filtering** to prevent weird word choices  
✅ **Fallback mechanisms** when data is sparse  
✅ **Model evaluation** using cross entropy  
✅ **Parameter optimization** for best generation quality  

---

## 🚀 What's Next?

You've now built a complete text generator using only counting and probability! This is impressive, but it has limitations:

1. **Data sparsity** - needs huge amounts of text for larger contexts
2. **No generalization** - can't handle patterns it hasn't seen
3. **Fixed context** - always uses the same number of previous words

**In Stage 2, we'll solve these problems with neural networks**, which can learn patterns from data and generalize to new situations.

---

## 📝 Final Stage 1 Homework

1. **Build your own complete generator** using text you choose
2. **Experiment with parameters** to find the best settings
3. **Compare different n-gram sizes** on your text
4. **Create something creative** - a story generator, poetry maker, etc.
5. **Explain the whole system** to someone using the 15-year-old test

**Congratulations!** You've completed Stage 1 and built your first language model from scratch. You now understand the fundamental principles that power all of modern AI language systems.

Ready for Stage 2: From Tables to Learning?
