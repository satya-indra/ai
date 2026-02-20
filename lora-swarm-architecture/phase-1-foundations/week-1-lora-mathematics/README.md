# 🔬 Week 1: LoRA Mathematics

> **Understanding why low-rank adaptation works and implementing it from scratch**

---

## 🎯 The Problem

Fine-tuning large language models is:
- **Expensive**: Updating 8B parameters requires massive compute
- **Risky**: Catastrophic forgetting of base capabilities
- **Inefficient**: Each task needs a full model copy

**The real question**: Can we achieve the same specialization with 99.9% fewer parameters?

---

## 🧠 Why LoRA Makes Sense

### The Feynman Explanation

Imagine you have a massive control panel with 8 billion knobs (the model weights).

**Full fine-tuning**: You adjust every single knob for your specific task.
**LoRA**: You add a small set of "override knobs" that nudge the original knobs slightly.

**Why this works**: Most task-specific adjustments are **low-rank** - they can be represented by a small number of parameters that affect many outputs in coordinated ways.

### Mathematical Intuition

Large weight matrices are often **overparameterized**. They contain redundant information.

Instead of learning a full update matrix `ΔW` (4096×4096 = 16.8M parameters), we learn:

```
ΔW = A × B
```

Where:
- `A` is 4096×r (r = rank, typically 8-64)
- `B` is r×4096
- Total parameters: 4096×r + r×4096 = 8192×r

For r=8: 65,536 parameters vs 16,777,216 (256x reduction!)

---

## 💻 What It Looks Like in Code

### Step 1: LoRA Layer Implementation

```python
# lora_from_scratch.py
import torch
import torch.nn as nn
import torch.nn.functional as F

class LoRALayer(nn.Module):
    """LoRA layer implemented from scratch"""
    
    def __init__(self, original_layer, rank=8, alpha=16):
        super().__init__()
        self.original_layer = original_layer
        self.rank = rank
        self.alpha = alpha
        
        # Get original weight shape
        self.in_features = original_layer.in_features
        self.out_features = original_layer.out_features
        
        # Freeze original weights
        original_layer.weight.requires_grad = False
        if original_layer.bias is not None:
            original_layer.bias.requires_grad = False
        
        # LoRA matrices (the "override knobs")
        self.lora_A = nn.Parameter(torch.randn(rank, self.in_features) * 0.01)
        self.lora_B = nn.Parameter(torch.zeros(self.out_features, rank))
        
        # Scaling factor
        self.scaling = self.alpha / self.rank
    
    def forward(self, x):
        # Original computation: y = xW^T + b
        original_output = self.original_layer(x)
        
        # LoRA computation: y = y + x(A^T B^T) * scaling
        lora_output = (x @ self.lora_A.T @ self.lora_B.T) * self.scaling
        
        return original_output + lora_output
    
    def get_lora_weights(self):
        """Get the effective LoRA weight matrix"""
        return (self.lora_B @ self.lora_A) * self.scaling

def demonstrate_lora_math():
    """Show how LoRA approximates weight updates"""
    print("=== LoRA Mathematics Demonstration ===")
    
    # Original weight matrix (simulated)
    original_weight = torch.randn(4096, 4096)
    
    # Full update (what we want to avoid)
    full_update = torch.randn(4096, 4096) * 0.01
    
    # LoRA approximation
    rank = 8
    lora_A = torch.randn(rank, 4096) * 0.01
    lora_B = torch.randn(4096, rank) * 0.01
    lora_update = lora_B @ lora_A
    
    print(f"Full update parameters: {full_update.numel():,}")
    print(f"LoRA update parameters: {lora_A.numel() + lora_B.numel():,}")
    print(f"Reduction: {full_update.numel() / (lora_A.numel() + lora_B.numel()):.1f}x")
    
    # Compare approximation quality
    mse = F.mse_loss(full_update, lora_update)
    print(f"Approximation MSE: {mse:.6f}")
    
    # Show that low-rank captures most information
    u, s, v = torch.svd(full_update)
    
    print(f"\nSingular values (top 10): {s[:10]}")
    print(f"Sum of top {rank} singular values: {s[:rank].sum():.2f}")
    print(f"Sum of all singular values: {s.sum():.2f}")
    print(f"Information captured: {s[:rank].sum() / s.sum():.2%}")

if __name__ == "__main__":
    demonstrate_lora_math()
```

### Step 2: Apply LoRA to a Simple Model

```python
# lora_model.py
import torch
import torch.nn as nn

class SimpleModel(nn.Module):
    """Simple model to demonstrate LoRA"""
    
    def __init__(self, input_size=512, hidden_size=256, output_size=10):
        super().__init__()
        self.layer1 = nn.Linear(input_size, hidden_size)
        self.layer2 = nn.Linear(hidden_size, hidden_size)
        self.layer3 = nn.Linear(hidden_size, output_size)
        self.relu = nn.ReLU()
    
    def forward(self, x):
        x = self.relu(self.layer1(x))
        x = self.relu(self.layer2(x))
        x = self.layer3(x)
        return x

def apply_lora_to_model(model, rank=8, alpha=16):
    """Apply LoRA to all linear layers in a model"""
    lora_layers = {}
    
    for name, module in model.named_modules():
        if isinstance(module, nn.Linear):
            # Create LoRA layer
            lora_layer = LoRALayer(module, rank=rank, alpha=alpha)
            lora_layers[name] = lora_layer
            
            # Replace original layer with LoRA layer
            parent_module = model
            for part in name.split('.')[:-1]:
                parent_module = getattr(parent_module, part)
            setattr(parent_module, name.split('.')[-1], lora_layer)
    
    return lora_layers

def test_lora_model():
    """Test LoRA model vs original model"""
    print("=== LoRA Model Test ===")
    
    # Create models
    original_model = SimpleModel()
    lora_model = SimpleModel()
    
    # Apply LoRA
    lora_layers = apply_lora_to_model(lora_model)
    
    # Copy weights
    with torch.no_grad():
        for (name1, module1), (name2, module2) in zip(
            original_model.named_modules(), 
            lora_model.named_modules()
        ):
            if isinstance(module1, nn.Linear) and isinstance(module2, LoRALayer):
                module2.original_layer.weight.copy_(module1.weight)
                if module1.bias is not None:
                    module2.original_layer.bias.copy_(module1.bias)
    
    # Test with sample input
    x = torch.randn(1, 512)
    
    with torch.no_grad():
        original_output = original_model(x)
        lora_output = lora_model(x)
    
    print(f"Original output shape: {original_output.shape}")
    print(f"LoRA output shape: {lora_output.shape}")
    print(f"Initial difference: {torch.norm(original_output - lora_output):.6f}")
    
    # Count parameters
    original_params = sum(p.numel() for p in original_model.parameters())
    lora_params = sum(p.numel() for p in lora_model.parameters() if p.requires_grad)
    
    print(f"\nOriginal parameters: {original_params:,}")
    print(f"LoRA trainable parameters: {lora_params:,}")
    print(f"Reduction: {original_params / lora_params:.1f}x")

if __name__ == "__main__":
    test_lora_model()
```

---

## 📊 The Math Behind It

### Low-Rank Matrix Approximation

Any matrix `W` can be approximated using singular value decomposition (SVD):

```
W = U Σ V^T ≈ U_r Σ_r V_r^T
```

Where we keep only the top `r` singular values.

**LoRA insight**: Most useful updates are concentrated in the top singular values.

### Parameter Efficiency

For a weight matrix of size `d × d`:

- **Full fine-tuning**: `d²` parameters
- **LoRA**: `2 × d × r` parameters
- **Reduction factor**: `d / (2r)`

For `d = 4096`, `r = 8`: **256x reduction**

### Why Low-Rank Works

1. **Task similarity**: Domain-specific tasks often require similar transformations
2. **Parameter redundancy**: Large models have many redundant parameters
3. **Gradient concentration**: Important updates concentrate in low-dimensional subspaces

---

## 🧪 Try It Yourself

### Exercise 1: Rank Selection Analysis

```python
# rank_analysis.py
def analyze_rank_effects():
    """Test how rank affects LoRA performance"""
    ranks = [1, 2, 4, 8, 16, 32, 64]
    
    # Simulate a weight update matrix
    target_update = torch.randn(512, 512) * 0.1
    
    results = []
    for rank in ranks:
        # Create LoRA approximation
        lora_A = torch.randn(rank, 512) * 0.01
        lora_B = torch.randn(512, rank) * 0.01
        lora_update = lora_B @ lora_A
        
        # Calculate approximation error
        mse = F.mse_loss(target_update, lora_update)
        
        # Parameter count
        param_count = lora_A.numel() + lora_B.numel()
        
        results.append({
            'rank': rank,
            'mse': mse.item(),
            'params': param_count,
            'reduction': target_update.numel() / param_count
        })
    
    print("Rank Analysis Results:")
    print("Rank | MSE | Params | Reduction")
    print("-" * 40)
    for result in results:
        print(f"{result['rank']:4d} | {result['mse']:8.6f} | {result['params']:6d} | {result['reduction']:6.1f}x")

if __name__ == "__main__":
    analyze_rank_effects()
```

### Exercise 2: Compare LoRA vs Full Fine-Tuning

```python
# comparison_study.py
def compare_training_methods():
    """Compare LoRA vs full fine-tuning on a simple task"""
    
    # Create synthetic task
    X = torch.randn(1000, 512)
    y = torch.randn(1000, 10)
    
    # Models
    full_model = SimpleModel()
    lora_model = SimpleModel()
    
    # Apply LoRA to one model
    lora_layers = apply_lora_to_model(lora_model, rank=8)
    
    # Copy initial weights
    with torch.no_grad():
        for (name1, module1), (name2, module2) in zip(
            full_model.named_modules(), 
            lora_model.named_modules()
        ):
            if isinstance(module1, nn.Linear) and isinstance(module2, LoRALayer):
                module2.original_layer.weight.copy_(module1.weight)
                if module1.bias is not None:
                    module2.original_layer.bias.copy_(module1.bias)
    
    # Training setup
    criterion = nn.MSELoss()
    
    # Full fine-tuning
    optimizer_full = torch.optim.Adam(full_model.parameters(), lr=0.001)
    
    # LoRA fine-tuning
    optimizer_lora = torch.optim.Adam(
        [p for p in lora_model.parameters() if p.requires_grad], 
        lr=0.001
    )
    
    # Train both models
    print("Training comparison...")
    
    for epoch in range(50):
        # Full model training
        optimizer_full.zero_grad()
        output_full = full_model(X)
        loss_full = criterion(output_full, y)
        loss_full.backward()
        optimizer_full.step()
        
        # LoRA model training
        optimizer_lora.zero_grad()
        output_lora = lora_model(X)
        loss_lora = criterion(output_lora, y)
        loss_lora.backward()
        optimizer_lora.step()
        
        if epoch % 10 == 0:
            print(f"Epoch {epoch}: Full Loss: {loss_full:.6f}, LoRA Loss: {loss_lora:.6f}")
    
    # Compare final performance
    with torch.no_grad():
        final_full = criterion(full_model(X), y)
        final_lora = criterion(lora_model(X), y)
    
    print(f"\nFinal Performance:")
    print(f"Full fine-tuning: {final_full:.6f}")
    print(f"LoRA fine-tuning: {final_lora:.6f}")
    print(f"Performance difference: {abs(final_full - final_lora):.6f}")

if __name__ == "__main__":
    compare_training_methods()
```

---

## 🤔 The Feynman Test

**Can you explain this to a 15-year-old?**

> "Imagine you have a giant sound mixing board with thousands of knobs. Instead of adjusting every knob for each song, you add a few 'preset knobs' that automatically adjust many other knobs in a coordinated way. LoRA is like those preset knobs - small changes that create big effects in the right direction."

If you can explain that, you understand LoRA mathematics.

---

## 🎯 What We Learned

✅ **LoRA reduces parameters** by using low-rank approximations  
✅ **Mathematical foundation**: `ΔW = AB` instead of full `ΔW`  
✅ **Practical implementation**: LoRA layers that wrap existing linear layers  
✅ **Rank selection tradeoff**: Higher rank = more parameters but better approximation  
✅ **Parameter efficiency**: 100-1000x reduction with minimal quality loss  

---

## 🚀 Next Week

Now that we understand LoRA mathematics, **Week 2** will focus on **Base Model Loading** - how to efficiently load and run large models with quantization.

We'll learn to load Llama 3 8B in < 8GB VRAM and build memory-efficient inference pipelines.

---

## 📝 Week 1 Checklist

- [ ] Implement LoRA layer from scratch
- [ ] Apply LoRA to a simple model
- [ ] Analyze rank selection effects
- [ ] Compare LoRA vs full fine-tuning
- [ ] Pass the 15-year-old explanation test
- [ ] Document parameter reduction and performance tradeoffs

**After Week 1, you'll understand the mathematics that makes efficient model specialization possible.**
