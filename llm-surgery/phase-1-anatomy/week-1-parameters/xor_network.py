# xor_network.py
# Week 1: What Is a Parameter Really?
# Pure NumPy implementation of neural network for XOR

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
        print(f"\nTraining for {epochs} epochs with learning rate {lr}...")
        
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
                print(f"Epoch {epoch}, Loss: {loss:.6f}")
        
        print("\nFinal weights (learned):")
        print(f"W1:\n{self.W1}")
        print(f"W2:\n{self.W2}")
        
        return loss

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
    final_loss = nn.train(X, y, epochs=10000, lr=0.1)
    
    # Test the trained network
    print("\n=== Testing Trained Network ===")
    predictions = nn.forward(X)
    
    print("\nDetailed Results:")
    for i in range(len(X)):
        input_pair = X[i]
        predicted = predictions[i][0]
        actual = y[i][0]
        rounded_pred = round(predicted)
        status = "✓" if rounded_pred == actual else "✗"
        print(f"Input: {input_pair} → Predicted: {predicted:.4f} ({rounded_pred}) Actual: {actual} {status}")
    
    print(f"\nFinal Loss: {final_loss:.6f}")
    
    # Show how the network "thinks"
    print("\n=== Network Internals ===")
    print("Hidden layer activations:")
    for i in range(len(X)):
        print(f"Input {X[i]} → Hidden: {nn.a1[i]} → Output: {nn.a2[i][0]:.4f}")

def demonstrate_weight_importance():
    """Show how individual weights affect the output"""
    print("\n=== Demonstrating Weight Importance ===")
    
    # XOR data
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
    y = np.array([[0], [1], [1], [0]])
    
    # Train a network
    nn = SimpleNeuralNetwork()
    nn.train(X, y, epochs=5000, lr=0.1)
    
    # Store original weights
    original_W1 = nn.W1.copy()
    original_W2 = nn.W2.copy()
    
    # Test original performance
    original_output = nn.forward(X)
    original_loss = np.mean((original_output - y) ** 2)
    
    print(f"\nOriginal performance - Loss: {original_loss:.6f}")
    
    # Now perturb each weight individually and see the effect
    print("\nEffect of perturbing individual weights:")
    
    # Perturb W1
    for i in range(original_W1.shape[0]):
        for j in range(original_W1.shape[1]):
            # Save original value
            original_val = nn.W1[i, j]
            
            # Perturb by 10%
            nn.W1[i, j] = original_val * 1.1
            
            # Calculate new loss
            perturbed_output = nn.forward(X)
            perturbed_loss = np.mean((perturbed_output - y) ** 2)
            
            # Restore original value
            nn.W1[i, j] = original_val
            
            print(f"W1[{i},{j}]: {original_val:.4f} → {original_val*1.1:.4f}, Loss: {original_loss:.6f} → {perturbed_loss:.6f}")
    
    # Perturb W2
    for i in range(original_W2.shape[0]):
        for j in range(original_W2.shape[1]):
            # Save original value
            original_val = nn.W2[i, j]
            
            # Perturb by 10%
            nn.W2[i, j] = original_val * 1.1
            
            # Calculate new loss
            perturbed_output = nn.forward(X)
            perturbed_loss = np.mean((perturbed_output - y) ** 2)
            
            # Restore original value
            nn.W2[i, j] = original_val
            
            print(f"W2[{i},{j}]: {original_val:.4f} → {original_val*1.1:.4f}, Loss: {original_loss:.6f} → {perturbed_loss:.6f}")

if __name__ == "__main__":
    test_xor()
    demonstrate_weight_importance()
