# lora_from_scratch.py
# Week 1: LoRA Mathematics - Implementation from scratch

import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
import numpy as np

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
        """Get effective LoRA weight matrix"""
        return (self.lora_B @ self.lora_A) * self.scaling
    
    def get_effective_weights(self):
        """Get the combined weight matrix"""
        return self.original_layer.weight + self.get_lora_weights()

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
    print("\n=== LoRA Model Test ===")
    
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

def analyze_rank_effects():
    """Test how rank affects LoRA performance"""
    print("\n=== Rank Analysis Results ===")
    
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
    
    print("Rank | MSE     | Params | Reduction")
    print("-" * 45)
    for result in results:
        print(f"{result['rank']:4d} | {result['mse']:8.6f} | {result['params']:6d} | {result['reduction']:6.1f}x")
    
    # Plot results
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 3, 1)
    ranks_list = [r['rank'] for r in results]
    mses = [r['mse'] for r in results]
    plt.plot(ranks_list, mses, 'bo-')
    plt.xlabel('Rank')
    plt.ylabel('MSE')
    plt.title('Approximation Error vs Rank')
    plt.xscale('log')
    
    plt.subplot(1, 3, 2)
    params = [r['params'] for r in results]
    plt.plot(ranks_list, params, 'ro-')
    plt.xlabel('Rank')
    plt.ylabel('Parameters')
    plt.title('Parameters vs Rank')
    plt.xscale('log')
    
    plt.subplot(1, 3, 3)
    reductions = [r['reduction'] for r in results]
    plt.plot(ranks_list, reductions, 'go-')
    plt.xlabel('Rank')
    plt.ylabel('Parameter Reduction')
    plt.title('Efficiency vs Rank')
    plt.xscale('log')
    
    plt.tight_layout()
    plt.savefig('rank_analysis.png')
    plt.show()
    
    print("Analysis plots saved as 'rank_analysis.png'")

def compare_training_methods():
    """Compare LoRA vs full fine-tuning on a simple task"""
    print("\n=== Training Comparison ===")
    
    # Create synthetic task
    torch.manual_seed(42)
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
            print(f"Epoch {epoch:2d}: Full Loss: {loss_full:.6f}, LoRA Loss: {loss_lora:.6f}")
    
    # Compare final performance
    with torch.no_grad():
        final_full = criterion(full_model(X), y)
        final_lora = criterion(lora_model(X), y)
    
    print(f"\nFinal Performance:")
    print(f"Full fine-tuning: {final_full:.6f}")
    print(f"LoRA fine-tuning: {final_lora:.6f}")
    print(f"Performance difference: {abs(final_full - final_lora):.6f}")
    
    # Parameter comparison
    full_params = sum(p.numel() for p in full_model.parameters())
    lora_params = sum(p.numel() for p in lora_model.parameters() if p.requires_grad)
    
    print(f"\nParameter Comparison:")
    print(f"Full model trainable: {full_params:,}")
    print(f"LoRA trainable: {lora_params:,}")
    print(f"Efficiency gain: {full_params / lora_params:.1f}x")

if __name__ == "__main__":
    demonstrate_lora_math()
    test_lora_model()
    analyze_rank_effects()
    compare_training_methods()
