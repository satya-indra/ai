# 🤖 AI Projects Repository

> Collection of AI projects, experiments, and study materials

## 📁 Repository Structure

```
ai/
├── README.md                    # Repository overview
├── ai-systems-architect/        # AI Systems Architect Study Plan
│   ├── README.md               # Study plan overview
│   ├── curriculum/             # 6-layer curriculum (lessons + projects)
│   └── projects/               # Completed projects and implementations
└── [future-projects]/          # Additional AI projects and experiments
```

---

## 🚀 Projects

### 🏗 AI Systems Architect Study Plan
**Status**: Active Development  
**Location**: [`ai-systems-architect/`](./ai-systems-architect/)

A comprehensive curriculum for learning AI system architecture from the outside-in. Covers 6 layers from user interface to evaluation systems.

**Progress**: ✅ Layer 0 complete | ✅ Layers 1-5 overviews complete

---

### 🧠 Build Your Own LLM
**Status**: Framework Complete  
**Location**: [`build-your-own-llm/`](./build-your-own-llm/)

First-principles, Feynman-style blueprint to build your own LLM from zero. Goes from bigram models to mini GPT in 6 stages over 10-12 weeks.

**Progress**: ✅ Complete roadmap and structure

---

### 🧠 LoRA Swarm Architecture
**Status**: Phase 1 Active  
**Location**: [`lora-swarm-architecture/`](./lora-swarm-architecture/)

Engineering-focused approach to building efficient AI specialization systems. Single frozen base model + many tiny task-specific adapters + smart routing. From mathematics to production deployment.

**Progress**: ✅ Complete roadmap | ✅ Phase 1 foundations with working code

---

## 🚀 Future Projects

This repository is structured to accommodate multiple AI projects and study materials. Each major work will have its own dedicated directory.

---

## 📋 Contributing

This is a personal learning repository. Feel free to explore the study materials and adapt them for your own learning journey.

---

## 📞 Contact

Questions about the AI Systems Architect study plan? Open an issue or discussion in the repository.

---

# 🏗 AI Systems Architect Study Plan

> **Architects start outside the model.**  
> We're going to build the full mental blueprint of an end-to-end LLM product — from user request to response — and identify every leverage point and failure mode.

---

## 🎯 Overview

This study plan is designed for **AI Systems Architects** who want to understand the complete architecture of LLM-powered products. Unlike typical approaches that start inside the transformer, we begin with the full system perspective and work our way inward.

The goal is to develop the mental models needed to design, build, and scale production AI systems that solve real business problems.

---

## 🧭 The 6-Layer Architecture

We'll build understanding through these six fundamental layers:

### **Layer 0 — The User Interface Layer**
- Chat UI, IDE plugins, API endpoints, Slack bots
- State management and conversation history
- Latency budgets and interaction design

### **Layer 1 — Orchestration Layer (The Brain Outside the Brain)**
- Decision logic and state management
- Single-shot vs ReAct loops vs multi-agent systems
- Tool calling and planning frameworks

### **Layer 2 — Retrieval & Knowledge Layer (RAG)**
- Document ingestion and chunking strategies
- Embedding models and vector stores
- Hybrid search and re-ranking systems
- Context assembly and memory extension

### **Layer 3 — The Model Layer**
- Model selection and sizing tradeoffs
- Open vs closed weights
- Context windows and fine-tuning decisions
- Quantization vs precision considerations

### **Layer 4 — Inference Optimization Layer**
- KV cache management and batching
- Token streaming and speculative decoding
- GPU memory constraints and multi-tenant serving
- Cost optimization strategies

### **Layer 5 — Monitoring & Evaluation**
- Prompt versioning and offline evaluation
- Human feedback loops and hallucination tracking
- Retrieval metrics and drift detection
- Defining and measuring "correctness"

---

## 🔄 Complete Request Flow

Understanding the end-to-end flow is crucial:

```
User Query → UI Layer → Orchestration → Retrieval → Context Assembly → Model Generation → Response Streaming → Evaluation
```

**Example Flow:** "Summarize all design decisions in our auth service"

1. **UI Layer**: Captures query and session context
2. **Orchestration**: Determines retrieval is needed
3. **Retrieval**: Searches embeddings for relevant code
4. **Context Assembly**: Combines retrieved chunks with prompt
5. **Model**: Generates summary with proper context
6. **Streaming**: Returns response incrementally
7. **Evaluation**: Logs for quality assessment

---

## 🔍 Architect Thinking: Leverage Points

The key architect skill is identifying which layer to modify when problems arise:

**Problem: Hallucination**
- **Layer 1**: Improve prompt engineering
- **Layer 2**: Enhance retrieval quality
- **Layer 2**: Add re-ranking systems
- **Layer 3**: Increase context window
- **Layer 3**: Switch to larger model
- **Layer 3**: Fine-tune on domain data
- **Layer 5**: Add verification models

**Problem: High Latency**
- **Layer 0**: Optimize UI streaming
- **Layer 1**: Reduce orchestration overhead
- **Layer 2**: Cache retrieval results
- **Layer 4**: Implement batching and quantization
- **Layer 4**: Optimize KV cache management

---

## 🧠 Core Mental Models

### 1. **LLM Product as System Components**
```
Prediction Engine + Memory Extension + Control Logic + Optimization + Evaluation
```

### 2. **Tradeoff Framework**
Every layer involves fundamental tradeoffs:
- **Cost vs Quality**
- **Latency vs Accuracy**
- **Complexity vs Maintainability**
- **Control vs Flexibility**

### 3. **Failure Mode Analysis**
Systems fail at specific layers:
- **UI**: Poor interaction design
- **Orchestration**: Unbounded loops, tool hallucination
- **Retrieval**: Low recall, poor chunking
- **Model**: Insufficient reasoning, context overflow
- **Inference**: Memory constraints, high costs
- **Evaluation**: No measurement, no improvement

---

## 📚 Deep Dive Modules

After mastering the 6-layer overview, choose specialized modules:

### Module 1: Retrieval System Design (RAG Done Properly)
- Advanced chunking strategies
- Hierarchical indexing
- Hybrid search architectures
- Context window optimization
- Real-time update mechanisms

### Module 2: Inference Cost & Scaling Tradeoffs
- GPU utilization patterns
- Multi-tenant serving strategies
- Cost per token optimization
- Auto-scaling policies
- Performance monitoring

### Module 3: Agent Orchestration Patterns
- ReAct vs tool-calling vs multi-agent
- State management patterns
- Error recovery strategies
- Planning vs execution separation
- Safety and constraint systems

### Module 4: Evaluation & Hallucination Control
- Automated evaluation frameworks
- Human-in-the-loop systems
- Hallucination detection methods
- Drift detection and adaptation
- Quality metrics and KPIs

### Module 5: Model Selection & Fine-tuning Strategy
- Model benchmarking methodologies
- Fine-tuning vs prompt engineering
- Domain adaptation techniques
- Model combination strategies
- Cost-benefit analysis frameworks

---

## 📁 Current Status

```
curriculum/
├── layer-0-user-interface/     ✅ Complete (7 files)
├── layer-1-orchestration/      ✅ Overview Complete (1 file)
├── layer-2-retrieval-knowledge/ ✅ Overview Complete (1 file)  
├── layer-3-model-layer/        ✅ Overview Complete (1 file)
├── layer-4-inference-optimization/ ✅ Overview Complete (1 file)
└── layer-5-monitoring-evaluation/ ✅ Overview Complete (1 file)
```

**Progress**: 6/6 layer overviews complete (100%)  
**Next Phase**: Detailed lessons and projects for each layer
- Study production systems and their tradeoffs
- Develop evaluation frameworks

### Phase 3: Integration (Weeks 7-8)
- Design complete end-to-end systems
- Practice troubleshooting across layers
- Build cost models and optimization strategies
- Create architectural decision frameworks

### Phase 4: Mastery (Ongoing)
- Analyze emerging architectures
- Contribute to open-source systems
- Develop pattern libraries
- Mentor others in systems thinking

---

## 🛠 Practical Exercises

### Exercise 1: Architecture Mapping
Take an existing AI product and map its components to the 6 layers. Identify potential failure modes and optimization opportunities.

### Exercise 2: Tradeoff Analysis
For a given use case, create a decision matrix comparing different architectural choices across all layers.

### Exercise 3: Failure Mode Diagnosis
Given specific system problems (hallucination, high latency, poor accuracy), identify which layer(s) need modification and why.

### Exercise 4: Cost Modeling
Build a complete cost model for an LLM product, including inference, retrieval, storage, and operational costs.

### Exercise 5: Evaluation Design
Design an evaluation framework for a specific use case, including automated metrics, human evaluation, and continuous improvement loops.

---

## 📋 Progress Tracking

- [ ] Understand all 6 layers and their interactions
- [ ] Map 3 real products to the architecture framework
- [ ] Complete hands-on projects for Layers 0-2
- [ ] Specialize in 2 deep dive modules
- [ ] Design a complete end-to-end system
- [ ] Build and optimize cost models
- [ ] Create evaluation frameworks
- [ ] Contribute to architectural patterns

---

## 🚀 Next Steps

**Start with Layer 0 and work systematically through each layer.** The architectural mindset comes from understanding how these layers interact and where the leverage points are.

**Remember:** Great AI architects don't just know about models—they understand systems. The magic isn't in the transformer; it's in how all these components work together to create value.

---

*"Most people start inside the transformer. Architects start outside the model."*
