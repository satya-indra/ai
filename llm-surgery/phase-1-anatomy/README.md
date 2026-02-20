# 🏛 Phase 1: The Atoms (Weeks 1-4)

> **Goal: Understand what a model physically is**

You are not learning AI.
You are learning **how numbers become behavior.**

---

## 📅 Weekly Structure

| Week | Focus | Key Concept | Feynman Test |
|------|-------|-------------|--------------|
| 1 | Parameters as Numbers | `y = Wx + b` | How do numbers create meaning? |
| 2 | Learning Mechanics | Backpropagation | How do gradients move sliders? |
| 3 | Physical Memory | Precision & Storage | Why doesn't quantization destroy intelligence? |
| 4 | Transformer Core | Self-Attention | Why does scaling matter? |

---

## 🎯 Phase Completion Goals

By the end of Phase 1, you will:

✅ **See knowledge stored as numbers** in actual weight matrices  
✅ **Understand learning as geometry** - not magic  
✅ **Calculate memory requirements** precisely  
✅ **Build a transformer from scratch** with full understanding  

---

## 🧪 Weekly Milestones

### Week 1: Parameter Literacy
- [ ] Implement XOR network in pure NumPy
- [ ] Print weights before/after training
- [ ] Explain weight changes geometrically
- [ ] Pass Feynman Milestone 1

### Week 2: Gradient Mechanics  
- [ ] Implement manual backpropagation
- [ ] Visualize gradient flow
- [ ] Explain learning rate as step size
- [ ] Show loss landscape geometry

### Week 3: Memory Physics
- [ ] Calculate VRAM for different precisions
- [ ] Implement quantization manually
- [ ] Explain noise tolerance
- [ ] Pass Feynman Milestone 2

### Week 4: Transformer Core
- [ ] Build 1-layer, 1-head transformer
- [ ] Implement attention from scratch
- [ ] Explain scaling term mathematically
- [ ] Train on tiny dataset

---

## 🛠 Implementation Structure

```
phase-1-atoms/
├── week-1-parameters/
│   ├── xor_network.py          # Pure NumPy implementation
│   ├── weight_visualization.py
│   └── feyman_test_1.md
├── week-2-backprop/
│   ├── manual_backprop.py      # No autograd
│   ├── gradient_visualization.py
│   └── loss_landscape.py
├── week-3-memory/
│   ├── precision_calculator.py # VRAM math
│   ├── quantization_demo.py
│   └── feyman_test_2.md
└── week-4-transformer/
    ├── tiny_transformer.py     # From scratch
    ├── attention_mechanism.py
    └── scaling_explanation.md
```

---

## 🧠 The Feynman Philosophy

Each week ends with a test: **Can you explain this to a 15-year-old using only first principles?**

No hand-waving. No "it just works." No appeals to intuition.

**Geometry. Algebra. Physics.**

If you can't explain it simply, you don't understand it deeply enough.

---

## 🚀 Start Here

Begin with **Week 1: What Is a Parameter Really?** and discover that neural networks are just clever applications of linear algebra.

Remember: **You're not learning AI. You're learning how numbers become behavior.**
