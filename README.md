<div align="center">

# Abhimanyu Bhagwati

**Applied AI Engineer** · Agentic LLM systems — MCP, multi-agent orchestration, RAG, evals — shipped to production

[![Portfolio](https://img.shields.io/badge/Portfolio-realabhi.tech-111111?style=flat-square&logo=vercel&logoColor=white)](https://realabhi.tech)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/abhimanyubhagwati/)
[![Email](https://img.shields.io/badge/Email-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:abhibhagwati97@gmail.com)
[![orbit-cli](https://img.shields.io/badge/pip_install_orbit--cli-3775A9?style=flat-square&logo=pypi&logoColor=white)](https://pypi.org/project/orbit-cli/)
[![TraceForge](https://img.shields.io/badge/pip_install_traceforge-3775A9?style=flat-square&logo=pypi&logoColor=white)](https://pypi.org/project/traceforge/)

</div>

---

I work as the embedded technical advisor inside enterprise accounts: run discovery on customer workflows, design the agentic LLM architecture, build the evals that prove it works, and own delivery through production rollout — in on-prem, governed, cost-constrained environments. Customer-facing since 2021, from German and Canadian telecom operators to US enterprise clients. Currently at **22nd Century Technologies**.

```python
about_me = {
    "role":    "Applied AI Engineer",
    "focus":   ["Multi-Agent Orchestration", "MCP", "RAG", "Evals & Observability"],
    "stack":   ["Python", "LangGraph", "NeMo", "Rust (PyO3)", "Kubernetes"],
    "process": "discovery → architecture → evals → production rollout",
}
```

---

## What I Work On

**Agentic Systems**
LangGraph orchestrators routing queries to Text-to-SQL and RAG sub-agents. MCP servers for dynamic schema injection. Tool-calling guardrails, per-agent trace IDs, and human review checkpoints before answers reach users.

**RAG & Retrieval**
Hybrid BM25 + dense retrieval over Milvus, pgvector, ChromaDB. IBM Granite reranking. RAGAS evaluation frameworks designed to be handed off, so client teams can track quality after I leave. On-prem inference where data never leaves the server.

**Fine-tuning & Governance**
12B Nemotron fine-tunes with NVIDIA NeMo on client schemas. LoRA. Hallucination reduction scoped, defended, and shipped under client AI governance review.

**Performance & Infrastructure**
Rust (PyO3) rewrites of hot paths behind existing Python interfaces. FastAPI. Docker, Kubernetes, AWS, Azure. CI/CD. Grafana/Prometheus observability and SLIs/SLOs.

---

## Open Source

Two agentic dev tools, built solo, published on PyPI.

### [orbit-cli](https://github.com/AbhimanyuBhagwati/orbit-cli) · `pip install orbit-cli`

> Local-first, multi-model DevOps CLI agent.

Turns a natural-language goal into a multi-step plan, routes subtasks to local models by capability, and executes with tiered confirmations. The safety layer is **deterministic by design** — 173 regex patterns across 4 risk tiers, with no LLM in the enforcement path — so a prompt-injected instruction gets no vote in what's blocked. Runs entirely on Ollama; nothing leaves your machine.

```bash
pip install orbit-cli
orbit do "find why my pods are crashing and fix it"
```

**300 tests across 56 modules · Apache 2.0**

### [TraceForge](https://github.com/AbhimanyuBhagwati/TraceForge) · `pip install traceforge`

> Evaluation and observability framework for tool-calling agents.

Records every tool call as a **SHA-256 content-addressed trace**, replays agent trajectories without re-running the model, fuzzes tool responses, and attributes failures with invariant mining.

```python
from traceforge import Tracer

tracer = Tracer()
with tracer.record() as t:
    result = agent.run(query)

t.replay()     # deterministic, no model calls
t.fuzz()       # surface edge cases
t.attribute()  # causal attribution
```

**183 tests · MIT**

---

## Other Projects

| Project | Description | Stack |
|---------|-------------|-------|
| FilingNectar | Local RAG over 74 SEC 10-K filings · 9,334 sections · 65% query improvement | FastAPI · Next.js · Ollama · RAGAS |
| gRPC Microservices | 100K+ daily requests · 30% latency reduction · 99.9% uptime | Go · gRPC · Prometheus |

---

## Where I've Worked

| | | |
|---|---|---|
| **22nd Century Technologies** | Applied AI Engineer | May 2025 – Present |
| **22nd Century Technologies** | AI Software Engineer Intern | Aug 2024 – May 2025 |
| **Commonwealth Cyber Initiative** | Cloud Research Engineer | Apr 2024 – Aug 2024 |
| **Rakuten Symphony** | SDE, Customer Engineering | Dec 2021 – Jun 2023 |

---

## Stack

```
Languages     Python (AsyncIO, FastAPI, PyTest) · Rust (PyO3) · Go · TypeScript · SQL
Agentic AI    MCP · LangGraph · LangChain · multi-agent orchestration · tool-calling · guardrails
Evaluation    RAGAS · eval frameworks · trace replay · fine-tuning (LoRA, NeMo) · LLM observability
Retrieval     Milvus · pgvector · ChromaDB · hybrid BM25 + dense · embeddings · reranking
Cloud & Infra AWS · Azure · Docker · Kubernetes · CI/CD · Ollama · SGLang · on-prem inference · Grafana
```

---

## Numbers

```
~17x faster           Rust (PyO3) rewrite of pipeline hot stages, in production
93% answer accuracy   Hybrid BM25 + dense retrieval over a 200+ document corpus
60% token reduction   Reworked ReAct action/observation schema to a client cost ceiling
35% fewer             Hallucinated table names, via MCP schema injection + NeMo fine-tune
40% less effort       Proposal drafting, human-in-the-loop agent in daily client workflow
99.7% data quality    Telemetry pipeline for a live 5G testbed of 72+ edge devices
```

---

<div align="center">

*M.S. Computer Science · Virginia Tech · 2025*
*B.Tech. Computer Science · Chandigarh University*

**Open to Applied AI · Forward-Deployed · AI Platform · LLM Systems roles**

</div>
