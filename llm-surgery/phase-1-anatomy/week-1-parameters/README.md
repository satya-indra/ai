# 🔬 Week 1: What Is a Parameter Really?

> **If weights are just numbers, how do they create meaning?**

---

## 🎯 The Problem

Neural networks seem magical. They understand language, recognize images, make decisions.

But at their core, they're just... numbers.

**The real question**: How can changing a single number (a weight) make a network better at understanding something?

---

## 🧠 Why This Solution Makes Sense

### The Feynman Explanation

Imagine you have a simple light dimmer switch.

The switch has a number from 0 to 100.
- 0 = completely off
- 100 = completely on  
- 50 = half brightness

**The number controls the behavior.**

Now imagine you have 1000 light switches, each connected to other switches in complex ways. By adjusting the numbers on these switches, you can create incredibly complex lighting patterns.

**Neural network weights are just dimmer switches.**

Each weight is a number that controls how much "signal" passes through. By adjusting thousands of these numbers, the network learns to produce the right "lighting pattern" (output) for any input.

---

## 💻 What It Looks Like in Code

### Step 1: The Simplest Neural Network

```python
# xor_network.py
import numpy as np

class SimpleNeuralNetwork:
    def __init__(self):
        # Initialize weights randomly
        # These are our "dimmer switches"
        np.random.seed(42)
        self.W1 = np.random.randn(2, 2)  # 2 inputs -> 2 hidden
        self.b1 = np.random.randn(2)     # Bias for hidden layer
        self.W2 = np.random.randn(2, 1)  # 2 hidden -> 1 output
        self.b2 = np.random.randn(1)     # Bias for output
        
        print("Initial weights (random):")
        print(f"W1:\n{self.W1}")
        print(f"W2:\n{self.W2}")
    
    def forward(self, X):
        """Forward pass: y = Wx + b"""
        # Hidden layer
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = 1 / (1 + np.exp(-self.z1))  # Sigmoid
        
        # Output layer
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = 1 / (1 + np.exp(-self.z2))  # Sigmoid
        
        return self.a2
    
    def train(self, X, y, epochs=10000, lr=0.1):
        """Train the network using backpropagation"""
        for epoch in range(epochs):
            # Forward pass
            output = self.forward(X)
            
            # Calculate loss
            loss = np.mean((output - y) ** 2)
            
            # Backpropagation (we'll implement this manually next week)
            # For now, let's just show the weights changing
            
            # Simple weight update (gradient descent approximation)
            dW2 = np.dot(self.a1.T, 2 * (output - y) / len(X))
            db2 = np.sum(2 * (output - y) / len(X), axis=0)
            
            dW1 = np.dot(X.T, np.dot(2 * (output - y) / len(X), self.W2.T) * self.a1 * (1 - self.a1))
            db1 = np.sum(np.dot(2 * (output - y) / len(X), self.W2.T) * self.a1 * (1 - self.a1), axis=0)
            
            # Update weights
            self.W2 -= lr * dW2
            self.b2 -= lr * db2
            self.W1 -= lr * dW1
            self.b1 -= lr * db1
            
            if epoch % 1000 == 0:
                print(f"Epoch {epoch}, Loss: {loss:.4f}")
        
        print("\nFinal weights (learned):")
        print(f"W1:\n{self.W1}")
        print(f"W2:\n{self.W2}")

def test_xor():
    """Test on XOR problem"""
    # XOR truth table
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
    y = np.array([[0], [1], [1], [0]])
    
    print("=== XOR Problem ===")
    print("Input:")
    print(X)
    print("Output:")
    print(y.flatten())
    
    # Create and train network
    nn = SimpleNeuralNetwork()
    nn.train(X, y)
    
    # Test the trained network
    print("\n=== Testing Trained Network ===")
    predictions = nn.forward(X)
    
    for i in range(len(X)):
        input_pair = X[i]
        predicted = predictions[i][0]
        actual = y[i][0]
        print(f"Input: {input_pair} → Predicted: {predicted:.4f}, Actual: {actual}")

if __name__ == "__main__":
    test_xor()
```

### Step 2: Visualizing Weight Changes

```python
# weight_visualization.py
import numpy as np
import matplotlib.pyplot as plt

class WeightVisualizer:
    def __init__(self):
        self.weight_history = []
        self.loss_history = []
    
    def track_weights(self, network, X, y, epochs=5000, lr=0.1):
        """Track how weights change during training"""
        for epoch in range(epochs):
            # Store current weights
            self.weight_history.append({
                'W1': network.W1.copy(),
                'W2': network.W2.copy(),
                'b1': network.b1.copy(),
                'b2': network.b2.copy()
            })
            
            # Forward pass and loss
            output = network.forward(X)
            loss = np.mean((output - y) ** 2)
            self.loss_history.append(loss)
            
            # Simple weight update
            dW2 = np.dot(network.a1.T, 2 * (output - y) / len(X))
            db2 = np.sum(2 * (output - y) / len(X), axis=0)
            dW1 = np.dot(X.T, np.dot(2 * (output - y) / len(X), network.W2.T) * network.a1 * (1 - network.a1))
            db1 = np.sum(np.dot(2 * (output - y) / len(X), network.W2.T) * network.a1 * (1 - network.a1), axis=0)
            
            network.W2 -= lr * dW2
            network.b2 -= lr * db2
            network.W1 -= lr * dW1
            network.b1 -= lr * db1
    
    def plot_weight_changes(self):
        """Plot how individual weights change over time"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        
        # Extract weight values over time
        W1_00 = [w['W1'][0, 0] for w in self.weight_history]
        W1_01 = [w['W1'][0, 1] for w in self.weight_history]
        W1_10 = [w['W1'][1, 0] for w in self.weight_history]
        W1_11 = [w['W1'][1, 1] for w in self.weight_history]
        
        W2_00 = [w['W2'][0, 0] for w in self.weight_history]
        W2_10 = [w['W2'][1, 0] for w in self.weight_history]
        
        epochs = range(len(self.weight_history))
        
        # Plot W1 weights
        axes[0, 0].plot(epochs, W1_00, label='W1[0,0]')
        axes[0, 0].plot(epochs, W1_01, label='W1[0,1]')
        axes[0, 0].plot(epochs, W1_10, label='W1[1,0]')
        axes[0, 0].plot(epochs, W1_11, label='W1[1,1]')
        axes[0, 0].set_title('Hidden Layer Weights (W1)')
        axes[0, 0].legend()
        
        # Plot W2 weights
        axes[0, 1].plot(epochs, W2_00, label='W2[0,0]')
        axes[0, 1].plot(epochs, W2_10, label='W2[1,0]')
        axes[0, 1].set_title('Output Layer Weights (W2)')
        axes[0, 1].legend()
        
        # Plot biases
        b1_0 = [w['b1'][0] for w in self.weight_history]
        b1_1 = [w['b1'][1] for w in self.weight_history]
        b2_0 = [w['b2'][0] for w in self.weight_history]
        
        axes[1, 0].plot(epochs, b1_0, label='b1[0]')
        axes[1, 0].plot(epochs, b1_1, label='b1[1]')
        axes[1, 0].plot(epochs, b2_0, label='b2[0]')
        axes[1, 0].set_title('Biases')
        axes[1, 0].legend()
        
        # Plot loss
        axes[1, 1].plot(epochs, self.loss_history)
        axes[1, 1].set_title('Loss Over Time')
        axes[1, 1].set_yscale('log')
        
        plt.tight_layout()
        plt.savefig('weight_changes.png')
        plt.show()
        
        print("Weight visualization saved as 'weight_changes.png'")

def demonstrate_weight_learning():
    """Show how weights learn to solve XOR"""
    from xor_network import SimpleNeuralNetwork
    
    # XOR data
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
    y = np.array([[0], [1], [1], [0]])
    
    # Create network and visualizer
    nn = SimpleNeuralNetwork()
    viz = WeightVisualizer()
    
    print("=== Tracking Weight Learning ===")
    viz.track_weights(nn, X, y, epochs=2000, lr=0.5)
    viz.plot_weight_changes()
    
    # Show final performance
    final_output = nn.forward(X)
    print("\n=== Final Performance ===")
    for i in range(len(X)):
        print(f"Input: {X[i]} → Output: {final_output[i][0]:.4f} (Expected: {y[i][0]})")

if __name__ == "__main__":
    demonstrate_weight_learning()
```

---

## 📊 The Math Behind It

### The Fundamental Equation

```
y = Wx + b
```

This is just:

- **W**: A matrix of numbers (weights)
- **x**: Input vector (the data)
- **b**: Bias vector (offset)
- **y**: Output vector (result)

### Geometric Interpretation

Each weight matrix `W` performs a **linear transformation**:

1. **Rotation**: Changes direction of vectors
2. **Scaling**: Changes magnitude of vectors  
3. **Shearing**: Changes angles between vectors

When you train a network, you're finding the right combination of rotations, scalings, and shears to map inputs to outputs.

### Why This Works for Language

Words become vectors (embeddings). The weight matrices transform these vectors through the network.

**Example**: "cat" → [vector] → [transformed] → "feline" vector

The weights learn the geometric relationships between word meanings.

---

## 🧪 The Feynman Milestone 1

**Question**: If weights are just numbers, how can changing one number slightly change the meaning of a sentence?

**Your Task**: Explain this using only:
- Linear algebra
- Geometry (rotation, stretching)
- No hand-waving

**Hint**: Think about how changing one element in a transformation matrix affects the entire transformation.

---

## 📝 Week 1 Checklist

- [ ] Run `xor_network.py` and see weights change
- [ ] Visualize weight changes with `weight_visualization.py`
- [ ] Explain `y = Wx + b` geometrically
- [ ] Pass Feynman Milestone 1
- [ ] Write your explanation in `feyman_test_1.md`

---

## 🚀 What You'll Understand

After this week, you'll know that:

1. **Neural networks are just linear algebra**
2. **Training is finding the right transformations**
3. **Weights are geometric parameters**
4. **"Learning" = adjusting transformation matrices**

**No magic. Just math.**

---

## 🎯 Next Week

Week 2: **Backpropagation** - How the network knows which way to adjust the weights.

You'll implement gradient descent manually and see exactly how learning moves the "sliders."
