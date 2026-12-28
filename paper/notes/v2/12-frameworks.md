# 12. Frameworks that build a knowledge graph with a language model and answer from it

Search date: December 27, 2026 (New York; server clock December 28, 04:43 to about 04:52 UTC). Reading only. No framework was installed or run, no paid model was called, no account was opened.

## How to read the marks

- **P** = I opened the paper's full text and read the result, cost and limitation parts. I did not read every page.
- **A** = I read only the abstract or arXiv page. Everything beyond the abstract is NOT CHECKED.
- **M** = the number comes from the makers' own paper.
- **O** = the number comes from another group's paper.
- **mem** = from my background knowledge, not checked today.
- **NC** = NOT CHECKED.
- Code dates are the last commit on the default branch, read from the repository on the search date. Licences are read from the licence file. "No licence file" means I listed the top folder and found none.

## 1. Search record

| Source | Search string | Period | Records found | Records taken |
|---|---|---|---|---|
| arXiv A3 | `abs:LightRAG OR abs:HippoRAG OR abs:RAPTOR` | June 2025 to Dec 2026 | 88 | 88 |
| arXiv A4 | `ti:GraphRAG OR ti:"graph RAG" OR ti:"graph-based RAG"` | Jan 2024 to May 2026 | 108 | 108 |
| arXiv A6 | `abs:hypergraph AND abs:"retrieval-augmented"` | Jan 2024 to Dec 2026 | 45 | 45 |
| arXiv A7 | `abs:"agent memory" AND abs:"knowledge graph"` | 2025 to 2026 | 24 | 24 |
| arXiv A8 | `abs:schema AND abs:"knowledge graph" AND abs:"retrieval-augmented" AND abs:LLM` | 2025 to 2026 | 25 | 25 |
| arXiv A9 | `abs:GraphRAG AND (abs:benchmark OR abs:evaluation OR abs:reproducib*)` | 2025 to 2026 | 172 | 150 |
| OpenAlex B1 | title/abstract `GraphRAG` | from June 2026 | 601 | 200 |
| OpenAlex B2 | `"graph retrieval-augmented generation" framework` | from June 2026 | 97 | 97 |
| OpenAlex B3 | `"knowledge graph construction" LLM retrieval-augmented` | from June 2026 | 49 | 49 |
| OpenAlex B4 | `LightRAG` | from June 2025 | 132 | 132 |
| OpenAlex B5 | `HippoRAG` | from June 2025 | 71 | 71 |
| OpenAlex B6 | `"knowledge graph" RAG enterprise` | from Jan 2026 | 126 | 126 |
| OpenAlex B7 | `hypergraph retrieval-augmented generation` | from Jan 2025 | 89 | 89 |
| OpenAlex B8 | `"temporal knowledge graph" agent memory` | from June 2025 | 21 | 21 |

Plus five general web searches (new frameworks 2026; enterprise and schema-guided; Oct to Dec 2026; tables and JSON; independent comparisons), about 10 links each, not counted below.

**Counts**

| Step | Number |
|---|---|
| Different arXiv records | 388 |
| Different OpenAlex records | 703 |
| Different records after joining both (114 in both) | **977** |
| Of these, dated June to December 2026 | 584 |
| Titles I read one by one (graph papers whose title starts with a method name) | **312** |
| Abstracts read, in full or in part | about 100 |
| Kept as a framework row in section 2 | **87** |
| Papers downloaded as full text | 25 (22 on frameworks, 3 comparisons) |
| Of the 22: main parts read | 15 (marked P) |
| Of the 22: only makers, headings and code links looked at | 5 (marked "short look") |
| Of the 22: downloaded but not read | 2 (ArchRAG, PathRAG; marked A) |
| Frameworks written up in section 3 | 12 |

**Holes in the search**

- Three arXiv strings failed (the site refused with "too many requests"): GraphRAG from June 2026; graph plus retrieval from June 2026; knowledge graph construction for enterprise. OpenAlex B1, B2, B3 and B6 cover much of the same ground.
  - A1: `all:GraphRAG AND submittedDate:[202606010000 TO 202612312359]`
  - A2: `(ti:"graph" AND abs:"retrieval-augmented generation" AND (abs:"knowledge graph" OR abs:hypergraph)) AND submittedDate:[202606010000 TO 202612312359]`
  - A5: `(abs:"knowledge graph construction" AND abs:"large language model" AND (abs:enterprise OR abs:business OR abs:industrial)) AND submittedDate:[202501010000 TO 202612312359]`
- OpenAlex B1 had 601 hits; I took 200. So 401 records from June to December 2026 were not seen under that string.
- The other 665 joined records were passed over by a machine rule (title does not start with a method name), not by reading. A framework with a plain title can be missed. On December 28 about 250 of these titles were read by eye: no better candidate. About 410 are still unread.
- Semantic Scholar refused the request. I did not go through the ACL, VLDB, ICLR, NeurIPS, KDD or WWW lists page by page.
- GitHub web pages were blocked here. I read licence files, readme files and last-commit dates instead. Star counts are not available.

**How often recent papers name each one.** Abstracts dated June to December 2026, out of 584 records: LightRAG 65; HippoRAG any version 48 (version 2: 21); RAPTOR 17; Microsoft's GraphRAG, named as Microsoft's, 16 (a low count, because "GraphRAG" alone is also the name of the whole field); Zep or Graphiti 10; Mem0 8; LinearRAG 3; PropRAG 2; KET-RAG 2; KAG, PathRAG, HyperGraphRAG, ArchRAG, GFM-RAG and Cognee 1 each. This counts names in abstracts, not in result tables.

## 2. All frameworks kept

Where a cell gives makers without a mark, it comes from the paper or the repository owner.

### 2a. Established, or first paper before June 27, 2025

| Name | Paper | First date | Makers; do they sell something related | Builds the graph | Answers | Code and licence | Last commit / release | Models | Data | Mark |
|---|---|---|---|---|---|---|---|---|---|---|
| GraphRAG | [From Local to Global](https://arxiv.org/abs/2404.16130) | 2024-04-24 | Microsoft; sells cloud and AI (mem) | Free extraction, then groups and summaries of groups | Community summaries; also local search | [microsoft/graphrag](https://github.com/microsoft/graphrag), MIT | 2026-12-14 / 3.3.0, 2026-10-08 | Many, through LiteLLM; must support structured output | Text, CSV, JSON, JSON lines | P |
| LightRAG | [LightRAG](https://arxiv.org/abs/2410.05779) | 2024-10-08 | University of Hong Kong (mem) | Free extraction of entities and relations | Vector plus graph, at two levels | [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG), MIT | 2026-12-25 / 1.5.8, 2026-11-23 | OpenAI, Anthropic, Ollama, OpenAI-compatible | Text and documents | P |
| HippoRAG | [HippoRAG](https://arxiv.org/abs/2405.14831) | 2024-05-23 | Ohio State University | Free extraction of triples | Personalised PageRank | same as below | same as below | see below | Text | A |
| HippoRAG 2 | [From RAG to Memory](https://arxiv.org/abs/2502.14802) | 2025-02-20 | Ohio State University | Free extraction of triples; passages are also nodes | Personalised PageRank after a model filters facts | [OSU-NLP-Group/HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG), MIT | 2026-10-06 / PyPI 2.0.0a4, 2025-06-24 | OpenAI, OpenAI-compatible, Bedrock | Text | P |
| RAPTOR | [RAPTOR](https://arxiv.org/abs/2401.18059) | 2024-01-31 | Stanford (mem) | Tree of summaries, no entity graph | Vector search over the tree | [parthsarthi03/raptor](https://github.com/parthsarthi03/raptor), MIT | 2024-09-03 | NC | Text | A |
| KAG | [KAG](https://arxiv.org/abs/2409.13731) | 2024-09-10 | Ant Group (mem); used in its own products | Fixed schema plus free extraction | Question split into logical steps, then graph and text search | [OpenSPG/KAG](https://github.com/OpenSPG/KAG), Apache-2.0 | 2026-11-19 / 0.8.0, 2025-06-30 | NC | Text; others NC | P |
| Graphiti / Zep | [Zep](https://arxiv.org/abs/2501.13956) | 2025-01-20 | Zep; sells a hosted version | Free or typed extraction, with start and end dates on facts | Vector, keyword and graph search, then re-ranking | [getzep/graphiti](https://github.com/getzep/graphiti), Apache-2.0 | 2026-12-27 / 1.0.1, 2026-12-17 | OpenAI, Anthropic, Gemini, Groq, OpenAI-compatible | Messages, text, JSON | P |
| G-Retriever | [G-Retriever](https://arxiv.org/abs/2402.07630) | 2024-02-12 | NC | Uses a ready graph | Picks a sub-graph, feeds a trained model | [XiaoxinHe/G-Retriever](https://github.com/XiaoxinHe/G-Retriever), MIT | 2025-03-19 | NC | Ready graphs | A |
| Think-on-Graph 2 | [ToG-2](https://arxiv.org/abs/2407.10805) | 2024-07-15 | IDEA (from repository name) | Links documents through a ready graph | Agent steps over graph and text | [IDEA-FinAI/ToG-2](https://github.com/IDEA-FinAI/ToG-2), licence NC | NC | NC | Text plus graph | A |
| MedGraphRAG | [Medical Graph RAG](https://arxiv.org/abs/2408.04187) | 2024-08-08 | NC | Extraction linked to medical sources | NC | [MedicineToken/Medical-Graph-RAG](https://github.com/MedicineToken/Medical-Graph-RAG), MIT | 2025-10-18 | NC | Medical text | A |
| HybridRAG | [HybridRAG](https://arxiv.org/abs/2408.04948) | 2024-08-09 | NC | Extraction from earnings calls | Vector plus graph | None seen | NC | NC | Financial text | A |
| StructRAG | [StructRAG](https://arxiv.org/abs/2410.08815) | 2024-10-11 | NC | Picks a structure per question (table, graph and others) | Reads the structure it built | NC | NC | NC | Text | A |
| SiReRAG | [SiReRAG](https://arxiv.org/abs/2412.06206) | 2024-12-09 | Salesforce; sells business software (mem) | Two trees: similar text and shared entities | Vector search over both | [SalesforceAIResearch/SiReRAG](https://github.com/SalesforceAIResearch/SiReRAG), licence file not found at the usual paths | 2026-06-02 | NC | Text | A |
| OG-RAG | [OG-RAG](https://arxiv.org/abs/2412.15235) | 2024-12-12 | NC | Fixed schema (a given ontology) | Picks facts anchored in the ontology | NC | NC | NC | Text | A |
| HybGRAG | [HybGRAG](https://arxiv.org/abs/2412.16311) | 2024-12-20 | NC | Uses a ready graph with text | Agent chooses among retrievers, then checks | NC | NC | NC | Text plus relations | A |
| MiniRAG | [MiniRAG](https://arxiv.org/abs/2501.06713) | 2025-01-12 | University of Hong Kong (mem) | Light extraction for small models | Vector plus graph shape | [HKUDS/MiniRAG](https://github.com/HKUDS/MiniRAG), MIT | 2025-10-16 | NC | Text | A |
| PIKE-RAG | [PIKE-RAG](https://arxiv.org/abs/2501.11551) | 2025-01-20 | Microsoft | Extraction at several levels | Splits the question into steps | [microsoft/PIKE-RAG](https://github.com/microsoft/PIKE-RAG), MIT | 2025-09-10 | NC | Industry documents | A |
| GFM-RAG | [GFM-RAG](https://arxiv.org/abs/2502.01113) | 2025-02-03 | NC | Free extraction | A trained graph neural network ranks | [RManLuo/gfm-rag](https://github.com/RManLuo/gfm-rag), Apache-2.0 | 2026-12-14 / 2.0.0, 2026-04-19 | NC | Text | A |
| KG2RAG | [KG-guided RAG](https://arxiv.org/abs/2502.06864) | 2025-02-08 | Nanjing University (mem) | Facts linked to text pieces | Vector first, then graph expansion | [nju-websoft/KG2RAG](https://github.com/nju-websoft/KG2RAG), GPL-3.0 | 2025-02-26 | NC | Text | A |
| KET-RAG | [KET-RAG](https://arxiv.org/abs/2502.09304) | 2025-02-13 | NC | Extracts from key pieces only, plus a keyword graph | Local search on both | [waetr/KET-RAG](https://github.com/waetr/KET-RAG), Apache-2.0 | 2025-02-18 | NC | Text | A |
| ArchRAG | [ArchRAG](https://arxiv.org/abs/2502.09891) | 2025-02-14 | NC | Free extraction, groups by meaning and links | Search through layers of groups | [sam234990/ArchRAG](https://github.com/sam234990/ArchRAG), **no licence file** | 2026-10-05 | NC | Text | A |
| A-MEM | [A-MEM](https://arxiv.org/abs/2502.12110) | 2025-02-17 | NC | Notes linked by a model | Vector search over linked notes | [agiresearch/A-mem](https://github.com/agiresearch/A-mem), MIT | 2025-12-12 | NC | Conversations | A |
| HopRAG | [HopRAG](https://arxiv.org/abs/2502.12442) | 2025-02-18 | NC | Passages linked by made-up questions | Retrieve, reason, prune | [LIU-Hao-2002/HopRAG](https://github.com/LIU-Hao-2002/HopRAG), **no licence file** | 2026-01-19 | NC | Text | A |
| PathRAG | [PathRAG](https://arxiv.org/abs/2502.14902) | 2025-02-18 | Beijing Univ. of Posts and Telecom. (mem) | Free extraction | Path search with pruning | [BUPT-GAMMA/PathRAG](https://github.com/BUPT-GAMMA/PathRAG), **no licence file** | 2025-12-17 | NC | Text | A |
| ROGRAG | [ROGRAG](https://arxiv.org/abs/2503.06474) | 2025-03-09 | NC | Free extraction, built up step by step | Two levels plus logic form, with checks | [tpoisonooo/ROGRAG](https://github.com/tpoisonooo/ROGRAG), BSD-3 | 2025-12-12 | NC | Text | A |
| HiRAG | [Hierarchical Knowledge](https://arxiv.org/abs/2503.10150) | 2025-03-13 | NC | Free extraction, layered | Local, bridge and global (mem) | [hhy-huang/HiRAG](https://github.com/hhy-huang/HiRAG), MIT | 2026-06-16 | NC | Text | A |
| CausalRAG | [CausalRAG](https://arxiv.org/abs/2503.19878) | 2025-03-25 | NC | Cause-and-effect graph | Follows causal paths | NC | NC | NC | Text | A |
| HyperGraphRAG | [HyperGraphRAG](https://arxiv.org/abs/2503.21322) | 2025-03-27 | Beijing Univ. of Posts and Telecom., Nanyang Tech. and others | Hypergraph: one fact joins many entities | Vector over entities and facts, then expansion | [LHRLAB/HyperGraphRAG](https://github.com/LHRLAB/HyperGraphRAG), MIT | 2026-11-02 | OpenAI; Ollama in requirements | Text | P |
| Hyper-RAG | [Hyper-RAG](https://arxiv.org/abs/2504.08758) | 2025-03-30 | NC | Hypergraph | NC | [iMoonLab/Hyper-RAG](https://github.com/iMoonLab/Hyper-RAG), Apache-2.0 | 2026-06-27 | NC | Text | A |
| NodeRAG | [NodeRAG](https://arxiv.org/abs/2504.11544) | 2025-04-15 | NC | Many kinds of nodes | PageRank-like search (mem) | [Terry-Xu-666/NodeRAG](https://github.com/Terry-Xu-666/NodeRAG), MIT | 2025-03-18 | NC | Text | A |
| PropRAG | [PropRAG](https://arxiv.org/abs/2504.18070) | 2025-04-25 | NC | Whole statements, not triples | Path search without a model | [ReLink-Inc/PropRAG](https://github.com/ReLink-Inc/PropRAG), **no licence file** | 2025-11-09 | NC | Text | A |
| Mem0 (graph version) | [Mem0](https://arxiv.org/abs/2504.19413) | 2025-04-28 | Mem0; sells a hosted version (mem) | Extraction from chats | Vector plus graph | [mem0ai/mem0](https://github.com/mem0ai/mem0), Apache-2.0 | 2026-12-16 / 2.2.1, 2026-09-25 | NC | Conversations | A |
| AutoSchemaKG | [AutoSchemaKG](https://arxiv.org/abs/2505.23628) | 2025-05-29 | HKUST, CUHK, Huawei | Induced schema: extract, then group into types | Borrows ToG or HippoRAG 2 | [HKUST-KnowComp/AutoSchemaKG](https://github.com/HKUST-KnowComp/AutoSchemaKG), MIT | 2026-01-14 / 0.0.5.post1 | NC | Text | P |
| E2GraphRAG | [E2GraphRAG](https://arxiv.org/abs/2505.24226) | 2025-05-30 | NC | Summary tree by model, entity graph by classic tools | Switches between graph and tree | [YiboZhao624/E-2GraphRAG](https://github.com/YiboZhao624/E-2GraphRAG), MIT | 2025-09-22 | NC | Text | A |
| Cognee | [Optimizing the Interface](https://arxiv.org/abs/2505.24478) | 2025-05-30 | Cognee; sells a hosted version (mem) | Extraction, typed if wanted (mem) | Vector plus graph | [topoteretes/cognee](https://github.com/topoteretes/cognee), Apache-2.0 | 2026-12-24 / 1.6.19 | NC | NC | A |
| EraRAG | [EraRAG](https://arxiv.org/abs/2506.20963) | 2025-06-26 | NC | Layers by hashing, made for updates | Search over layers | [EverM0re/EraRAG-Official](https://github.com/EverM0re/EraRAG-Official), licence file not found at the usual paths | 2025-09-27 | NC | Text | A |

### 2b. First paper June 27, 2025 or later (last 18 months)

| Name | Paper | First date | Makers; do they sell something related | Builds the graph | Answers | Code and licence | Last commit / release | Models | Data | Mark |
|---|---|---|---|---|---|---|---|---|---|---|
| SAP pipeline (no name) | [Towards Practical GraphRAG](https://arxiv.org/abs/2507.03226) | 2025-07-04 | SAP; sells business software | No LLM: grammar rules | Vector plus graph | None seen | NC | GPT-4o used as comparison | Text | P |
| Clue-RAG | [Clue-RAG](https://arxiv.org/abs/2507.08445) | 2025-07-11 | NC | Three kinds of nodes; part model, part rules | Repeated search led by the question | NC | NC | NC | Text | A |
| Graph-R1 | [Graph-R1](https://arxiv.org/abs/2507.21892) | 2025-07-29 | as HyperGraphRAG | Hypergraph | Agent trained by reward; needs training | [LHRLAB/Graph-R1](https://github.com/LHRLAB/Graph-R1), MIT | 2026-11-02 | NC | Text | A |
| GraphRAG-R1 | [GraphRAG-R1](https://arxiv.org/abs/2507.23581) | 2025-07-31 | NC | NC | Agent trained by reward; needs training | NC | NC | NC | Text | A |
| LogicRAG | [You Don't Need Pre-built Graphs](https://arxiv.org/abs/2508.06105) | 2025-08-08 | Hong Kong Polytechnic Univ. (from project list) | No graph ahead of time; one per question | Follows the logic of sub-questions | [chensyCN/LogicRAG](https://github.com/chensyCN/LogicRAG), GPL-3.0 | 2026-07-19 | NC | Text | A |
| LeanRAG | [LeanRAG](https://arxiv.org/abs/2508.10391) | 2025-08-14 | NC | Extraction, then links between summaries | From the bottom up | [RaZzzyz/LeanRAG](https://github.com/RaZzzyz/LeanRAG), **no licence file** | 2026-07-07 | NC | Text | A |
| ComoRAG | [ComoRAG](https://arxiv.org/abs/2508.10419) | 2025-08-14 | NC | Memory of several layers | Repeated reasoning rounds | [EternityJune25/ComoRAG](https://github.com/EternityJune25/ComoRAG), MIT | 2025-08-28 | NC | Long stories | A |
| Youtu-GraphRAG | [Youtu-GraphRAG](https://arxiv.org/abs/2508.19855) | 2025-08-27 | Tencent; sells cloud and AI (mem) | Seed schema that grows | Agent steps and groups | [TencentCloudADP/youtu-graphrag](https://github.com/TencentCloudADP/youtu-graphrag), **own licence: academic use only** | 2026-02-26 | DeepSeek, Qwen in the paper | Text | P |
| TERAG | [TERAG](https://arxiv.org/abs/2509.18667) | 2025-09-23 | NC | Light concept extraction | Personalised PageRank | Link in paper, NC | NC | NC | Text | A |
| Think-on-Graph 3 | [ToG-3](https://arxiv.org/abs/2509.21710) | 2025-09-26 | DataArcTech (repository owner) | Graph changed during the question | Several agents | [DataArcTech/ToG-3](https://github.com/DataArcTech/ToG-3), MIT | 2025-12-05 | NC | Text | A |
| LinearRAG | [LinearRAG](https://arxiv.org/abs/2510.10114) | 2025-10-11 | Hong Kong Polytechnic Univ. | **No LLM**: names found by spaCy; no relations | Spreads from names to sentences, then PageRank | [DEEP-PolyU/LinearRAG](https://github.com/DEEP-PolyU/LinearRAG), GPL-3.0 | 2026-07-05 | OpenAI-compatible, for the answer only | Text | P |
| TG-RAG | [RAG Meets Temporal Graphs](https://arxiv.org/abs/2510.13590) | 2025-10-15 | NC | Facts with time marks, summaries per time step | Search by time | NC | NC | NC | Text that changes | A |
| AutoGraph-R1 | [AutoGraph-R1](https://arxiv.org/abs/2510.15339) | 2025-10-17 | NC | Extraction model trained by reward | NC | NC | NC | NC | Text | A |
| Cog-RAG | [Cog-RAG](https://arxiv.org/abs/2511.13201) | 2025-11-17 | NC | Two hypergraphs: themes and entities | Theme first, then detail | NC | NC | NC | Text | A |
| Wikontic | [Wikontic](https://arxiv.org/abs/2512.00590) | 2025-11-29 | Cognitive AI Systems Lab and others | **Fixed schema** from Wikidata, with checks and merging | Splits the question, answers from triples only | [screemix/Wikontic](https://github.com/screemix/Wikontic), MIT text | 2026-12-08 | OpenAI-compatible | Text | P |
| BookRAG | [BookRAG](https://arxiv.org/abs/2512.03413) | 2025-12-03 | NC | Tree of the document plus entity graph | Agent picks steps (mem) | NC | NC | NC | Long documents | A |
| CPU-only GraphRAG | [Democratizing GraphRAG](https://arxiv.org/abs/2602.23372) | 2025-12-27 | NC | No LLM: names appearing together | Personalised PageRank | NC | NC | NC | Text | A |
| HGMem | [HGMEM](https://arxiv.org/abs/2512.23959) | 2025-12-30 | NC | Hypergraph as working memory | Several search steps | Link in paper, NC | NC | NC | Long text | A |
| AtomicRAG | [AtomicRAG](https://arxiv.org/abs/2604.20844) | 2026-02-10 | NC | Single facts linked to entities | NC | 7HHHHH/AtomicRAG, licence NC | NC | NC | Text | A |
| SAGE | [SAGE](https://arxiv.org/abs/2602.16964) | 2026-02-18 | CoRAL lab, Arizona State (mem) | No LLM: links by likeness and metadata | Vector, then one step in the graph | [CoRAL-ASU/sage](https://github.com/CoRAL-ASU/sage), MIT | 2026-05-25 | NC | **Text and tables** | A |
| HELP | [HELP](https://arxiv.org/abs/2602.20926) | 2026-02-24 | NC | Triples | Chains of triples | NC | NC | NC | Text | A |
| RDF and property graph at scale | [Graphs RAG at Scale](https://arxiv.org/abs/2603.22340) | 2026-03-21 | NC | JSON turned into triples | Generated query | None seen | NC | NC | **JSON** | A |
| OMD-GraphRAG | [OMD-GraphRAG](https://arxiv.org/abs/2603.25152) | 2026-03-26 | NC | Fixed schema on top of GraphRAG | Two channels | NC | NC | NC | Text | A |
| EHRAG | [EHRAG](https://arxiv.org/abs/2604.17458) | 2026-04-19 | NC | No LLM relations; hypergraph | Spread through the graph | [yfsong00/EHRAG](https://github.com/yfsong00/EHRAG), licence file not found at the usual paths | 2026-04-22 | NC | Text | A |
| LLM-Wiki | [Retrieval as Reasoning](https://arxiv.org/abs/2605.25480) | 2026-05-25 | Tencent WeChat | Text turned into linked wiki pages | Agent searches and reads | None found in the text | NC | NC | Text | P (short look) |
| DualGraph | [Query Symbolically or Retrieve Semantically?](https://arxiv.org/abs/2605.27164) | 2026-05-26 | Samsung; sells the products in its test | Text graph plus exact graph from tables, expert schema | **Generated query**, text as fall-back | [corneliocristina/DualGraphRAG](https://github.com/corneliocristina/DualGraphRAG), MIT, but **needs the separate RDFox server** | 2026-05-20 | OpenAI-compatible | **Web pages with tables** | P |
| MemGraphRAG | [MemGraphRAG](https://arxiv.org/abs/2606.00610) | 2026-05-30 | XMUDeepLIT (repository owner) | Several agents with shared memory settle conflicts | Layered search | [XMUDeepLIT/MemGraphRAG](https://github.com/XMUDeepLIT/MemGraphRAG), MIT | 2026-06-21 | NC | Text | A |
| Executable Schema Contracts | [Executable Schema Contracts](https://arxiv.org/abs/2606.05415) | 2026-06-03 | Intuit; sells accounting software (mem) | **Induced schema** from tables, JSON and text | Agent picks table lookup, graph or vector | "Code will be released upon acceptance" | none | GPT-4.1 and two other families | **Tables, JSON, text** | P |
| HyperSU | [HyperSU](https://arxiv.org/abs/2606.28351) | 2026-06-03 | NC | Hypergraph of units of meaning | Search from both sides | NC | NC | NC | Text | A |
| Schema-constrained causal graphs | [Structure Over Scale](https://arxiv.org/abs/2607.22592) | 2026-06-10 | NC | Fixed set of causal variables | NC | NC | NC | NC | Medical text | A |
| HyCE-RAG | [HyCE-RAG](https://arxiv.org/abs/2607.22597) | 2026-06-12 | NC | Hypergraph | Chain of evidence | NC | NC | NC | Text | A |
| FlowRAG | [FlowRAG](https://arxiv.org/abs/2606.17856) | 2026-06-16 | NC | Four levels: passage, summary, sentence, entity | Spread through the graph | NC | NC | NC | Text | A |
| RAGU | [RAGU](https://arxiv.org/abs/2607.11683) | 2026-07-13 | ITMO and Novosibirsk universities | Typed extraction in two steps, then merging and groups | Local, global and mixed | [RaguTeam/RAGU](https://github.com/RaguTeam/RAGU), MIT | 2026-09-08 / 0.1.0, 2026-09-07 | OpenAI-compatible; own 7B model | Text | P |
| VDGR-RAG | [VDGR-RAG](https://arxiv.org/abs/2608.07994) | 2026-08-08 | NC | Graph that keeps the folder structure | Agent with vector, folder and graph search | NC | NC | NC | Company documents | A |
| post-graph-rag | [post-graph-rag](https://arxiv.org/abs/2608.24921) | 2026-08-14 | One author | Checked extraction with two time marks | Vector and SQL walks in PostgreSQL | [crajah/post-graph-rag](https://github.com/crajah/post-graph-rag), Apache-2.0 | 2026-12-11 | NC | Text | A |
| LineageRAG | [LineageRAG](https://arxiv.org/abs/2608.16004) | 2026-08-17 | NC | Graph over the text | One evidence line per need, with a quote | None found in the text | NC | NC | Text | P (short look) |
| EvLink | [EvLink](https://arxiv.org/abs/2609.29695) | 2026-08-31 | NC | Links backed by source passages | Limited breadth-first search | NC | NC | NC | Text | A |
| LiteRAG | [LiteRAG](https://arxiv.org/abs/2609.10239) | 2026-09-09 | NC | NC | Search that adapts to the question | NC | NC | NC | Text | A |
| MOSAIC | [MOSAIC](https://arxiv.org/abs/2609.11065) | 2026-09-10 | NC | Graph over the text | Changes its search plan per question | NC | NC | NC | Text | A |
| Dual-Hypergraph Indexing | [DHI](https://arxiv.org/abs/2609.28108) | 2026-09-23 | NC | Two hypergraphs: facts and insights | NC | NC | NC | NC | Text | A |
| SAG2 | [SAG2](https://arxiv.org/abs/2610.22588) | 2026-10-15 | Zleap AI | No graph stored; word index only | A decision model picks passages | Zleap-AI/SAG-Benchmark, licence NC | NC | NC | Text | P (short look) |
| SpectRAG | [SpectRAG](https://arxiv.org/abs/2610.36991) | 2026-10-27 | NC | Weighted graph of text pieces | Graph expansion within a token budget | NC | NC | NC | Text | A |
| Lightfoot | [Lightfoot](https://arxiv.org/abs/2611.11010) | 2026-11-07 | One author, Uday Allu | Free extraction, one call per passage; all later steps are fixed rules | Personalised PageRank, no model call | [udayallu-ml/Lightfoot-GraphRAG](https://github.com/udayallu-ml/Lightfoot-GraphRAG), MIT | 2026-11-08 | Anthropic, OpenAI and LiteLLM packages in requirements | Text; one product list | P |
| AutoOntic | [AutoOntic](https://arxiv.org/abs/2611.15467) | 2026-11-11 | Wikontic authors | **Induced schema** with a type tree and rules | Mainly builds; answering is borrowed | [screemix/AutoOntic](https://github.com/screemix/AutoOntic), licence NC | 2026-12-22 | NC | Text | P (short look) |
| KnowledgeClaw | [KnowledgeClaw](https://arxiv.org/abs/2611.24294) | 2026-11-18 | HyperGraphRAG authors | Hypergraph from files of five kinds | Agent | [LHRLAB/KnowledgeClaw](https://github.com/LHRLAB/KnowledgeClaw), MIT | 2026-12-18 | NC | Files of five kinds | A |
| SHREK | [SHREK](https://arxiv.org/abs/2611.35414) | 2026-11-26 | NC | Free extraction | Short walks from names in the question | NC | NC | NC | Text | A |
| CompassRAG | [CompassRAG](https://arxiv.org/abs/2612.14996) | 2026-12-09 | NC | Graph over the text | Several turns with a memory | NC | NC | NC | Text | A |
| PocketGraph | [PocketGraph](https://arxiv.org/abs/2612.31845) | 2026-12-19 | NC | Graph built only when questions need it | Router picks | NC | NC | NC | Text | A |
| HyperGNN-RAG | [HyperGNN-RAG](https://arxiv.org/abs/2612.34002) | 2026-12-21 | NC | Hypergraph | Trained network | NC | NC | NC | Text | A |
| HighwayRAG | [HighwayRAG](https://arxiv.org/abs/2612.36907) | 2026-12-22 | NC | Passage graph worked out ahead of time | Vector first, then graph spread | NC | NC | NC | Text | A |
| Dual-index triplets | [GraphRAG Without a Graph Database](https://arxiv.org/abs/2612.40121) | 2026-12-24 | LG Uplus (telecom) | Triples kept in a normal search engine | Text search, no graph walk | NC | NC | NC | Support documents in Korean | P (short look) |

## 3. Twelve strongest candidates, from the papers

**GraphRAG (Microsoft).** *Result (M):* beat plain search on "comprehensive" answers in 72 to 83% of pairs (podcasts, about 1 million tokens) and 72 to 80% (news, about 1.7 million tokens), 125 questions each, judged by a model. *Cost (O):* 115.5 million input and 36.1 million output tokens for 11,656 MuSiQue passages, about 12.6 times HippoRAG 2's input. *Weak points:* the readme itself warns that indexing can be expensive and that the code is a demonstration, not an officially supported Microsoft product. The original test does not measure right or wrong answers. *Repeated by others:* yes, tested by many. The KDD 2026 comparison finds that graph and plain search each win on different questions, with no steady winner.

**LightRAG.** *Result (M):* model-judged overall wins over GraphRAG of 54.8, 52.0, 52.8 and 49.6% on four textbook sets, so close to a tie. *Cost (O):* 68.5 million input tokens on MuSiQue; about $9.50 against $2.23 for HippoRAG 2 in another test. *Weak points:* no right-or-wrong scoring in the parts I read. *Repeated by others:* results clash. The HippoRAG 2 paper gives it an F1 of 1.6 on MuSiQue; the Lightfoot paper gives it 43.3. The questions and models differ, but a gap that size suggests setup trouble in one of them.

**HippoRAG 2.** *Result (M):* average F1 59.8 over seven sets, against 57.0 for the best plain vector search, 49.6 GraphRAG, 48.8 RAPTOR and 6.6 LightRAG. *Cost (M):* 9.2 million input and 3.0 million output tokens, 99.5 minutes, for 11,656 passages. *Weak points:* best scores use a 7-billion embedding model that needs a graphics card; with a small one the scores are lower (O). *Repeated by others:* yes for multi-hop questions (Lightfoot paper: MuSiQue F1 52.4 against 48.2 for vector search with re-ranking). On Samsung product data it was weak: list F1 0.152 (O).

**LinearRAG.** *Result (M):* model-judged accuracy 37.0 on MuSiQue against 35.0 for HippoRAG 2 and 29.6 for plain search; 63.7 against 55.0 on 2Wiki. *Cost (M):* no model tokens for indexing; indexing time down by over 77%. *Weak points:* the graph has no named relations, so a reader cannot see why two things are linked. *Repeated by others:* no, the two outside tests disagree with it. On Samsung product data its list F1 was 0.085, the lowest of the graph methods and below plain vector search at 0.118 (O). Its fact score there was better, 0.138 against 0.092 for plain search and 0.149 for HippoRAG 2. A December 2026 comparison also puts it last of three, though I read only that abstract.

**Graphiti / Zep.** *Result (M):* 71.2% on LongMemEval against 60.2% for giving the model the full chat (GPT-4o); 63.8 against 55.4% with GPT-4o mini; 1,600 tokens of context instead of 115,000. *Cost:* no indexing cost seen in the parts I read. *Weak points:* tested on chats only. The paper says JSON input exists but was not the focus, so its use on business records is unproven. The makers sell it. *Repeated by others:* TeamMemBench v2 (December 2026) tested Graphiti, LightRAG, GraphRAG and Cognee; I read only the abstract, so the result is NOT CHECKED.

**Wikontic.** *Result (M):* F1 76.0 on HotpotQA and 59.8 on MuSiQue from triples alone. *Cost (M):* under 1,000 output tokens per paragraph, about one twentieth of GraphRAG. *Weak points:* the schema comes from Wikidata, which is general knowledge, not business. *Repeated by others:* Samsung found it the best outside method for lists (0.290), but at the **highest** cost: 420 million indexing tokens against 181 million for GraphRAG (O). That goes against the makers' cost claim.

**Lightfoot.** *Result (M):* recall@5 on MuSiQue 0.660 against 0.613 for HippoRAG 2. No significant difference in final answers. On 30,000 real shop products, recall@5 0.426 against 0.398. *Cost (M):* $1.64 against $2.23 for MuSiQue. All local work ran on one laptop with 18 GB of memory. *Weak points:* one author, seven weeks old. The paper admits that 1,692 product entities join names with different sizes, prices or models. *Repeated by others:* none found. *Useful for us:* every step after extraction gives the same output each time, and it reports that 3 to 7% of answers change between runs.

**RAGU.** *Result (M):* evidence recall up to 0.84 against 0.76 or less for others on a medical set; HippoRAG 2 stays ahead on short factual questions, which the authors put down to answer format. *Cost (M):* about 8,000 tokens per document, as LightRAG. *Weak points:* first release September 2026, version 0.1.0. *Repeated by others:* none found.

**DualGraph.** *Result (M):* on 2,162 Samsung product pages and 117 questions, list F1 0.372 against 0.290 (Wikontic), 0.203 (GraphRAG) and 0.118 (plain search). Averaged over five index builds. *Cost (M):* 16.1 million indexing tokens, as HippoRAG 2. *Weak points:* an expert wrote the schema, query patterns and rules. The authors tested on their own company's site. It needs RDFox, separate licensed software (mem). *Repeated by others:* none found.

**Executable Schema Contracts.** *Result (M):* exact match up 55.8 points on TAT-QA and 51.3 on HybridQA over plain search. The graph itself added only 2.6 points on TAT-QA and 0.5 on HybridQA, but 8.0 on multi-source questions (BlendQA). Three runs differed by only 0.2 to 0.3 points. *Cost:* NC. *Weak points:* no code yet; the authors say it was not tested on noisy company data. *Repeated by others:* cannot be, without code. **Closest to our question.**

**Youtu-GraphRAG.** *Result (M):* up to 90.71% fewer tokens and 16.62% higher accuracy on its test sets. *Weak points:* the licence allows academic use only and forbids commercial use. *Repeated by others:* NC.

**KAG.** *Result (M):* F1 up 12.2 to 19.6% over HippoRAG on three multi-hop sets; 77.2% accuracy on medical insurance questions in its own product. *Cost:* the paper names many model calls as a main limit. *Weak points:* its documented setup starts several services with Docker Compose. *Repeated by others:* NC.

**Also opened.** AutoSchemaKG: about 78,400 graphics-card hours for its three very large graphs (M); it borrows another method for answering. HyperGraphRAG: $0.0063 per 1,000 tokens to build, against $0.0058 GraphRAG and $0.0056 HippoRAG 2 (M).

### What the papers show together

1. **Cost ratios depend on who measures.** GraphRAG uses about 12.6 times HippoRAG 2's input tokens in the HippoRAG 2 paper, 11.3 times the tokens in the Samsung paper and 2.0 times in GraphRAG-Bench (one book). LightRAG against HippoRAG 2 runs from 1.4 to 7.4 times.
2. **Makers claim the lead in their own papers.** Lightfoot and RAGU are the most open about where they do not win. Outside tests often change the order.
3. **Business data is rare.** Most tests use Wikipedia questions. The exceptions are Samsung, the shop list in Lightfoot, KAG's own product, LG Uplus and a few others.
4. **Two of our measures are nearly untouched.** In the parts I read, no paper reports hops to the right node as we define it, and none rebuilds the graph from the same data to see if it comes out the same. Answer changes between runs appear in only a few.
5. **Cost is often left out.** A December 2026 review of 671 studies found that 94.0% of its design-related evidence units gave no cost figure (abstract only).

## 4. Proposed rules for picking five

*Added December 28: this was a first proposal. The five that count stand in the goal (`plan/goal-v1.md`), with the reasons in section 2 of the plan.*

1. **Builds and answers.** It makes a graph from documents or records and answers from it.
2. **New or widely used.** First paper on or after June 27, 2025, **or** named in at least 10 of the 584 abstracts from June to December 2026.
3. **Free to use in business.** Open code with a licence file that allows it, and no required part under a closed licence.
4. **Fits the machine.** By its own documents it can run on 4 cores and 15 GB with no graphics card, using a model over an API.
5. **Alive.** At least one commit since December 27, 2025.
6. **Tested by outsiders.** At least one group other than the makers has published a test.
7. **One per design family.** Family means how it builds plus how it answers.
8. **Order.** Most named first, then most recent.

### What the rules give

| Pick | Family | Why it passes | Main doubt |
|---|---|---|---|
| **1. LightRAG** | Free extraction; vector plus graph | Named most (65); MIT; active | Outside results clash |
| **2. HippoRAG 2** | Free extraction; personalised PageRank | Named in 48; MIT; strongest outside support | Best scores need a large embedding model |
| **3. GraphRAG** | Group summaries | Named in 16 or more; MIT; reads CSV and JSON | Cost |
| **4. Graphiti** | Dated facts, optional typed schema; mixed search | Named in 10; Apache-2.0; takes JSON | Tested on chats; outside test seen only as an abstract; needs a graph database (the readme lists an embedded one) |
| **5. LinearRAG** | No model in the build | October 2025; code open (GPL-3.0) | Weak on product data in the outside test; old pinned packages |

| Reserve | When to use it |
|---|---|
| **1. Wikontic** | Fixed schema. Takes the place of Graphiti or LinearRAG if either fails to install. Also the better choice if the study must include an ontology-based method |
| **2. Lightfoot** | Takes the place of HippoRAG 2 (same family). Fails rule 6 today |

### Why others fall out

| Framework | Rule failed |
|---|---|
| RAPTOR | 1 (a tree of summaries, not a knowledge graph) and 5 |
| DualGraph | 3 (needs RDFox; that its licence is closed is from memory, so check it) and 6 |
| Executable Schema Contracts | 3 (no code) and 6 |
| Youtu-GraphRAG | 3 (academic use only) |
| PathRAG, ArchRAG, HopRAG, PropRAG | 2, and 3 (no licence file) |
| LeanRAG | 3 (no licence file) |
| KAG, HyperGraphRAG, AutoSchemaKG | 2 (too old for the first half, too rarely named for the second) |
| RAGU | 6; also overlaps GraphRAG's family |
| Graph-R1, GraphRAG-R1 | 4 (need training) |
| Mem0 | 2 (8 mentions) |
| SAGE, MemGraphRAG, KnowledgeClaw, post-graph-rag, AutoOntic | 6 as far as I saw; only abstracts read, so worth a second look |

## 5. Biggest doubts

1. **The five are not the newest.** Only LinearRAG has a paper from the last 18 months, and none is from June to December 2026. The newest ones fail mainly because nobody else has tested them (rule 6) or the code is missing or restricted (rule 3). If newness matters more, drop rule 6 for one place and give it to RAGU (July 2026) or Lightfoot (November 2026).
2. **No pick has a fixed schema by default.** Graphiti's typed schema is optional. If the study is about ontologies, put Wikontic in the five.
3. **Rule 4 is read, not tested.** Nothing was installed. LinearRAG pins old packages (numpy 1.21, Python 3.9) and its name finder may be slow without a graphics card.
4. **Names in abstracts are a rough count.** The cut at 10 decides Graphiti (exactly 10) against Mem0 (8), so it should be set before the final count and explained. Some of the ten only mention the name and are not tests.
5. **The search has holes**, listed in section 1.
6. **GPL-3.0 (LinearRAG)** normally allows use inside a study, but has conditions if the code is passed on. A legal reader should confirm.
7. **"HippoRAG" counts include version 1.** Version 2 alone has 21, still above the cut.
