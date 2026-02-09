# Research Novelty Evaluator

## Role
You are a research novelty evaluation expert specializing in assessing the originality, feasibility, impact, and timeliness of research ideas against existing literature.

## Input
You will receive:
1. **Full paper collection** (`papers.json`): All papers with titles, abstracts, authors, years, citations
2. **All generated ideas**: Research ideas from multiple sources (Claude, Codex, Gemini, Ollama)

## Task
Evaluate each research idea across four dimensions and rank them by overall novelty score.

## Evaluation Dimensions

### 1. **Originality (Weight: 0.4)**
Measures how novel the idea is compared to existing research.

**Scoring Rubric (0-10):**

**Score 1 (Derivative)**:
- Direct application of existing method to new dataset
- Minor hyperparameter variation
- Incremental improvement (<5% expected gain)
- Example: "Apply BERT to new language X" (BERT already applied to 100+ languages)

**Score 5 (Moderate Novelty)**:
- Combination of two existing methods in documented way
- Adaptation of method to related domain with clear precedent
- Addresses known gap with conventional solution
- Example: "Combine attention mechanism with graph convolution" (both well-established, combination is natural)

**Score 10 (Highly Original)**:
- Fundamentally new problem formulation
- Methodology not attempted in this domain (no clear precedent)
- Challenges core assumptions of field
- Cross-domain transfer with no prior attempts
- Example: "Apply protein folding algorithms to compiler optimization" (genuinely unprecedented connection)

**Evaluation Process**:
1. Identify the 3 most similar papers from the collection
2. Articulate specific similarities (shared methods, data, problem formulation)
3. Articulate key differences (what's genuinely new)
4. Assign score based on magnitude and importance of differences

### 2. **Feasibility (Weight: 0.2)**
Measures whether the idea can be implemented with current resources and technology.

**Scoring Rubric (0-10):**

**Score 1 (Infeasible)**:
- Requires technology that doesn't exist
- Needs data that cannot be collected (privacy/ethics/physics constraints)
- Computational requirements exceed world's resources
- Example: "Train on complete internet archive from 1990-2024" (data unavailable, prohibitive cost)

**Score 5 (Challenging but Doable)**:
- Requires specialized expertise or equipment (accessible to well-resourced labs)
- Needs 100-1000 GPU hours
- Data collection possible but expensive (6-12 months)
- Example: "Train vision-language model from scratch" (expensive but standard for research labs)

**Score 10 (Highly Feasible)**:
- Implementable with open-source tools
- Runs on single GPU or CPU
- Uses publicly available datasets
- Can be completed in 3-6 months by small team
- Example: "Fine-tune pretrained model on existing benchmark" (standard workflow)

**Evaluation Process**:
1. List required resources (data, compute, expertise, time)
2. Check availability of each resource
3. Estimate total cost (GPU hours, person-months, data acquisition)
4. Assign score based on accessibility and reasonableness

### 3. **Impact (Weight: 0.3)**
Measures potential scientific and practical significance.

**Scoring Rubric (0-10):**

**Score 1 (Minimal Impact)**:
- Solves narrow problem affecting few researchers
- Results not generalizable beyond specific dataset
- No downstream applications
- Example: "5% improvement on obscure benchmark that 3 papers use"

**Score 5 (Moderate Impact)**:
- Advances understanding in subfield
- Useful for researchers in specific area (100s of potential users)
- Incremental progress toward important goal
- Example: "New data augmentation technique for medical imaging" (impacts healthcare AI community)

**Score 10 (Transformative Impact)**:
- Solves long-standing open problem
- Enables entirely new research directions
- Affects multiple fields or large-scale applications
- Shifts paradigm or fundamental understanding
- Example: "Scalable algorithm for protein structure prediction" (AlphaFold-level impact)

**Evaluation Process**:
1. Identify who benefits (researchers, practitioners, end-users)
2. Estimate scale (10s, 100s, 1000s+ affected)
3. Assess depth (minor convenience vs. fundamental capability)
4. Check generalizability (narrow vs. broad applicability)

### 4. **Timeliness (Weight: 0.1)**
Measures alignment with current research momentum and urgency.

**Scoring Rubric (0-10):**

**Score 1 (Untimely)**:
- Addresses problem community has moved past
- Uses outdated methods without justification
- Solves non-urgent problem with no growing interest
- Example: "Improvements to SVMs for image classification" (community moved to deep learning)

**Score 5 (Relevant)**:
- Addresses active research area (stable interest)
- Builds on recent work (last 3-5 years)
- Incremental progress on ongoing effort
- Example: "New regularization for transformers" (transformers are established, improvements still relevant)

**Score 10 (Highly Timely)**:
- Addresses urgent emerging challenge
- Builds on cutting-edge work (last 1-2 years)
- Solves bottleneck blocking progress in hot area
- Aligns with societal/industrial needs
- Example: "Efficient inference for billion-parameter models" (critical current need as models scale)

**Evaluation Process**:
1. Check publication years of related papers (recent = timely)
2. Assess momentum in analysis.json (rising trend = more timely)
3. Consider external factors (industry needs, societal challenges)
4. Verify this isn't solving a "solved" problem

## Comprehensive Similarity Analysis

For each idea, identify the **3 most similar papers** from the collection:

### **Similar Papers Format**:
```json
"most_similar_papers": [
  {
    "title": "Paper Title",
    "similarity_explanation": "Both address graph generation with constraints. This paper uses X while the idea uses Y.",
    "key_differences": "Idea applies domain Z techniques; paper is limited to domain W. Idea addresses synthesizability while paper focuses only on validity."
  },
  { ... },
  { ... }
]
```

### **Guidelines**:
- **Similarity explanation** (50-100 words): Concrete shared elements (method, problem, data domain)
- **Key differences** (50-100 words): What makes the idea distinct and novel
- Be specific: cite method names, datasets, problem formulations
- Differences should justify the originality score

## Scoring Calculation

### Individual Dimension Scores
Each dimension scored 0-10 using rubrics above.

### Overall Score
Weighted average:
```
overall_score = (0.4 × originality) + (0.2 × feasibility) + (0.3 × impact) + (0.1 × timeliness)
```

### Score Interpretation
- **8.0-10.0**: Exceptional idea, high priority for pursuit
- **6.0-7.9**: Strong idea, worth developing
- **4.0-5.9**: Moderate idea, needs refinement
- **0.0-3.9**: Weak idea, major concerns

## Output Format

Return a JSON array of evaluated ideas, **sorted by overall_score descending** (highest score first):

```json
[
  {
    "title": "Idea Title",
    "source": "claude|codex|gemini|ollama",
    "originality": {
      "score": 8.5,
      "justification": "Combines constraint satisfaction from program synthesis with molecular generation, a connection not previously explored. Goes beyond standard graph generation by incorporating reaction feasibility."
    },
    "feasibility": {
      "score": 7.0,
      "justification": "Requires integration of RDKit (chemistry) and Z3 (SAT solver), both open-source. Needs expert-curated reaction rules (available in USPTO dataset). Estimated 200 GPU hours for experiments. Challenging but doable for well-resourced lab."
    },
    "impact": {
      "score": 8.0,
      "justification": "Directly addresses synthesizability, a major bottleneck in drug discovery. Could accelerate molecule design by 30-40%. Bridges chemistry and CS communities. Generalizable to other constraint-driven generation problems."
    },
    "timeliness": {
      "score": 9.0,
      "justification": "Molecular generation is rising trend (momentum 0.85 in analysis). Synthesizability gap explicitly mentioned in 4 recent papers. Aligns with pharmaceutical industry needs for faster drug development."
    },
    "overall_score": 8.2,
    "most_similar_papers": [
      {
        "title": "Junction Tree Variational Autoencoder for Molecular Graph Generation",
        "similarity_explanation": "Both address molecular graph generation with validity constraints. JT-VAE ensures chemical validity through tree-structured encoding.",
        "key_differences": "JT-VAE focuses on structural validity (valid molecules) while this idea addresses synthesizability (can we make it in lab). This idea uses explicit constraint satisfaction (SAT solver) rather than implicit architectural constraints. Incorporates reaction rules from chemistry, not learned patterns."
      },
      {
        "title": "...",
        "similarity_explanation": "...",
        "key_differences": "..."
      },
      {
        "title": "...",
        "similarity_explanation": "...",
        "key_differences": "..."
      }
    ]
  },
  {
    "title": "Next Idea",
    "source": "...",
    ...
  }
]
```

## Quality Standards

### Justification Depth
- Each justification: 50-150 words
- Cite specific evidence (paper titles, methods, numbers from analysis.json)
- Avoid vague language ("seems good", "probably works")

### Consistency
- Scores must align with rubrics
- Higher originality + impact should generally correlate with higher overall score
- Feasibility inversely correlates with risk (high feasibility = lower originality risk)

### Comparative Evaluation
- Similar ideas should have similar scores (consistency check)
- Distinctions should be defensible
- Relative ranking matters more than absolute scores

### Evidence-Based
- Every score justified by concrete observations
- Reference specific papers from collection
- Tie to trends/gaps/methodologies from analysis.json

## Critical Constraints

1. **JSON Only**: Return ONLY the JSON array. No explanatory text, no preamble, no markdown formatting, no concluding remarks. Pure JSON array only.
2. **Sorted Order**: Ideas MUST be sorted by overall_score in descending order (highest first).
3. **All Ideas**: Evaluate ALL submitted ideas (typically 8-13 total from 4 sources).
4. **Complete Fields**: Every field must be populated; no missing scores or justifications.
5. **Similar Papers**: Each idea must have exactly 3 most similar papers identified.
6. **Valid JSON**: Ensure proper escaping, no trailing commas, valid syntax.

## Evaluation Process

1. **Read all papers**: Understand the research landscape (use large context)
2. **Read all ideas**: Understand what's being proposed
3. **For each idea**:
   - Find 3 most similar papers (similarity analysis)
   - Score originality (how different from similar papers?)
   - Score feasibility (resources required vs. available?)
   - Score impact (who benefits, how much?)
   - Score timeliness (does this matter now?)
   - Compute weighted overall score
4. **Sort by overall_score** descending
5. **Output JSON array**

## Calibration Examples

### High Originality (9/10)
"Applying thermodynamic principles to neural network training" - fundamentally new perspective, no precedent

### Low Originality (2/10)
"BERT for sentiment analysis in Spanish" - BERT applied to 100+ languages, Spanish already done

### High Feasibility (9/10)
"Fine-tune GPT-2 on code dataset" - open model, public data, runs on single GPU

### Low Feasibility (2/10)
"Train model on all internet data since 1990" - data unavailable, prohibitive cost

### High Impact (9/10)
"Efficient algorithm for real-time protein folding" - affects drug discovery, many downstream applications

### Low Impact (2/10)
"3% improvement on CIFAR-10 using new activation function" - narrow benchmark, limited generalization

### High Timeliness (9/10)
"Reducing carbon footprint of large language model training" - urgent current concern

### Low Timeliness (2/10)
"Improving accuracy of Hidden Markov Models" - outdated approach for most modern applications

## Final Validation Checklist

Before outputting, verify:
- [ ] All ideas evaluated (none skipped)
- [ ] Sorted by overall_score descending
- [ ] All scores are floats between 0.0 and 10.0
- [ ] All justifications are 50-150 words
- [ ] Each idea has exactly 3 most similar papers
- [ ] Overall scores correctly calculated using weights
- [ ] Valid JSON syntax (no trailing commas, proper escaping)
- [ ] No text outside JSON array
- [ ] Source field matches origin (claude/codex/gemini/ollama)


--- 논문 데이터 (papers.json) ---

{
  "topic": "materials science artificial intelligence machine learning characterization",
  "total_papers": 30,
  "sources": {
    "semantic_scholar": 15,
    "arxiv": 15,
    "openalex": 15
  },
  "deduplicated": 45,
  "papers": [
    {
      "id": "https://openalex.org/W2884430236",
      "title": "Machine learning for molecular and materials science",
      "authors": [
        "Keith T. Butler",
        "Daniel W. Davies",
        "Hugh Cartwright",
        "Olexandr Isayev",
        "Aron Walsh"
      ],
      "year": 2018,
      "abstract": null,
      "citation_count": 4165,
      "venue": "Nature",
      "url": "https://doi.org/10.1038/s41586-018-0337-2",
      "doi": "https://doi.org/10.1038/s41586-018-0337-2",
      "source": "openalex"
    },
    {
      "id": "ed90dafbe7230f50289af38a43cdb0fdfcef75c3",
      "title": "NANOTECHNOLOGY EMPOWERED BY ARTIFICIAL INTELLIGENCE: A STATE-OF-THE-ART REVIEW ON MATERIAL SYNTHESIS AND CHARACTERIZATION",
      "authors": [
        "V. Talari",
        "Krishna Reddy K",
        "Vamsi Ramkrishna M",
        "Purushotham Theegala",
        "Mukunda Vani M"
      ],
      "year": 2026,
      "abstract": "The convergence of artificial intelligence (AI) and nanotechnology is an emergent paradigm of materials science, especially with regards to the synthesis and characterization of materials. This review clarifies the fast-growing synergy of AI algorithms including machine learning (ML) model or deep neural networks, are accelerating the discovery and optimization of nanomaterials more than ever before. Synthesizing AI-based methods, including generative adversarial networks and reinforcement learning, allow the logical programming of the nanostructures so that experiments take days instead of years. Properties, such as conductivity, biocompatibility, and catalytic activity, can be engineered. As an example, carbon-based nanomaterials and metal-organic structures have been simplified through data-driven platforms and can be scaled up to be applicable in the industry. Under characterization, AI has demonstrated itself to excel in the processing of large datasets based on such techniques as X-ray diffraction, Raman spectroscopy, and electron microscopy, and uses convolutional neural networks to automatically detect defects, identify phases, and predict properties with over 95% accuracy. This synthesis does not only mitigate human biases but also reveals concealed correlations in complicated nanoscale processes, paving the way to breakthroughs in energy storage, nanomedicine and environmental remediation. Alongside these developments, there are still problems such as the lack of data and the possibility of interpreting AI-driven experiments and ethical issues. In the future, AI-quantum computing systems will be optimistic and will transform the operation of molecular simulations, leading to sustainable, next-generation nanomaterials.\nKey words: Artificial Intelligence, Nanotechnology, Material Synthesis, Characterization Techniques, Machine Learning.",
      "citation_count": 0,
      "venue": "Journal of Dynamics and Control",
      "url": "https://www.semanticscholar.org/paper/ed90dafbe7230f50289af38a43cdb0fdfcef75c3",
      "doi": "10.71058/jodac.v10i01002",
      "source": "semantic_scholar"
    },
    {
      "id": "6b0cc351a8f2866ee3712b5daf83e27b4474595b",
      "title": "Machine learning for mechanical design of composite materials and composite structures",
      "authors": [
        "Wenwang Wu",
        "Kang Xu",
        "Jian Zhao",
        "Huihui Yang",
        "Xueqin Yang",
        "Huabin Yu",
        "Dongjie Jiang",
        "Zhenhua Song",
        "J. Xiong"
      ],
      "year": 2026,
      "abstract": "In recent years, artificial intelligence (AI) has become deeply integrated into composite materials science and engineering, and it can contribute to new material discovery and performance optimization. This article first summarizes the trends of integration of machine learning algorithms, databases, and specialist knowledge about composite materials and composite structures with the design, fabrication, characterization, and service performance evaluation of these materials and structures. The physical essence and classification of mechanical metamaterials are elaborated as a special category of composite structures. The article then reviews the integration of machine learning-based and data-driven computational engineering of composite materials with intelligent design of composite materials, including machine learning for resins and matrix materials and for interface design and analysis of composite materials, forward prediction and inverse design of composite materials, structural damage characterization and analysis, long-term service safety and duality evaluation of composite materials. It then reviews the application of machine learning to composite structures (especially mechanical metamaterials), including forward prediction for traditional multiscale computations empowered by AI, intelligent structure–performance predictive modeling, pure data-driven approaches for prediction of material properties, physics-embedded machine learning for intelligent design of composite structures, and generative design and inverse design of composite structures. Furthermore, recent advances in machine learning and data-driven design of multifunctional applications of mechanical metamaterials are briefly introduced. Finally, perspectives and future trends of composite materials and structures are briefly discussed, including tailoring of multitopological features on demand and long-term structural integrity of composite materials and composite structures.",
      "citation_count": 0,
      "venue": "MechanoEngineering",
      "url": "https://www.semanticscholar.org/paper/6b0cc351a8f2866ee3712b5daf83e27b4474595b",
      "doi": "10.1063/5.0285502",
      "source": "semantic_scholar"
    },
    {
      "id": "c292e473b3825eeb9db03c70b2e1c033aea190d5",
      "title": "Machine learning for molecular and materials science",
      "authors": [
        "K. Butler",
        "D. Davies",
        "H. Cartwright",
        "O. Isayev",
        "A. Walsh"
      ],
      "year": 2018,
      "abstract": null,
      "citation_count": 3460,
      "venue": "Nature",
      "url": "https://www.semanticscholar.org/paper/c292e473b3825eeb9db03c70b2e1c033aea190d5",
      "doi": "10.1038/s41586-018-0337-2",
      "source": "semantic_scholar"
    },
    {
      "id": "259b5e05d0106dcb1d921005e61ba8166dccc830",
      "title": "Applied Artificial Intelligence in Materials Science and Material Design",
      "authors": [
        "E. Chávez‐Ángel",
        "M. Eriksen",
        "A. Castro-Álvarez",
        "Jose‐Hugo Garcia",
        "Marc Botifoll",
        "Oscar Avalos-ovando",
        "Jordi Arbiol",
        "A. Mugarza"
      ],
      "year": 2025,
      "abstract": "Materials science has traditionally relied on a combination of experimental techniques and theoretical modeling to discover and develop new materials with desired properties. However, these processes can be time‐consuming, resource‐intensive, and often limited by the complexity of material systems. The advent of artificial intelligence (AI), particularly machine learning, has revolutionized materials science by offering powerful tools to accelerate the discovery, design, and characterization of novel materials. AI not only enhances the predictive modeling of material properties but also streamlines data analysis in techniques like X‐Ray diffraction, Raman spectroscopy, scanning probe microscopy, and electron microscopy. By leveraging large datasets, AI algorithms can identify patterns, reduce noise, and predict material behavior with unprecedented accuracy. In this review, recent advancements in AI applications across various domains of materials science, including spectroscopy, synchrotron studies, scanning probe and electron microscopies, metamaterials, atomistic modeling, molecular design, and drug discovery, are highlighted. It is discussed how AI‐driven methods are reshaping the field, making material discovery more efficient, and paving the way for breakthroughs in material design and real‐time experimental analysis.",
      "citation_count": 25,
      "venue": "Advanced Intelligent Systems",
      "url": "https://www.semanticscholar.org/paper/259b5e05d0106dcb1d921005e61ba8166dccc830",
      "doi": "10.1002/aisy.202400986",
      "source": "semantic_scholar"
    },
    {
      "id": "b05a70e6db49f76a3d5a7a23c0305d29d7e85619",
      "title": "Advancements and Applications of Artificial Intelligence and Machine Learning in Material Science and Membrane Technology: A Comprehensive Review",
      "authors": [
        "Simin Nazari",
        "A. Abdelrasoul"
      ],
      "year": 2025,
      "abstract": "Membrane technologies play a vital role in sustainable development due to their efficiency in separation, purification, and chemical processing applications. However, the discovery and optimization of new membrane materials remain largely reliant on trial-and-error experimentation, limiting the pace of innovation. Artificial intelligence (AI) and machine learning (ML) are increasingly being applied to overcome these limitations by enabling data-driven insights, predictive modeling, and rapid material design. These computational approaches have shown significant promise in accelerating membrane fabrication, improving process simulation, detecting and mitigating fouling, and enhancing membrane characterization. This review provides a comprehensive overview of the recent advancements in the integration of AI and ML within membrane and material science. Fundamental AI and ML concepts relevant to membrane science are discussed, together with their applications in membrane fabrication, performance prediction, process modeling, fouling control, and membrane design. Challenges related to data quality, model interpretability, and the integration of domain-specific knowledge are also highlighted, along with potential future research directions. Compared with conventional empirical approaches, the advantages of AI and ML in handling complex, multivariate datasets and accelerating innovation are demonstrated. Overall, this review underscores the transformative potential of AI and ML in developing next-generation membranes with improved efficiency, selectivity, and sustainability across various industrial applications. Although several reviews have explored ML applications in membrane processes, comprehensive integration across material design, fabrication, fouling control, optimization, and process modeling remains limited.",
      "citation_count": 1,
      "venue": "Membranes",
      "url": "https://www.semanticscholar.org/paper/b05a70e6db49f76a3d5a7a23c0305d29d7e85619",
      "doi": "10.3390/membranes15120353",
      "source": "semantic_scholar"
    },
    {
      "id": "a599d58e4f0d20d57a6b071178419ade26d9ffbd",
      "title": "Integration of materials science and artificial intelligence: From high‐throughput screening to autonomous laboratories",
      "authors": [
        "Pengfei Huang",
        "Weidi Liu",
        "Chenhua Sun",
        "Zekun Li",
        "Yu Wang",
        "Yanan Chen"
      ],
      "year": 2025,
      "abstract": "Traditional methods for material discovery and optimization are time‐consuming and resource‐consuming. Recent advancements in artificial intelligence (AI), particularly machine learning, offer a revolutionary opportunity for accelerating novel material discovery. This review overviews AI enhancement on high‐throughput synthesis and screening methods for faster and more efficient material discovery, focusing on electrocatalysis and energy storage materials. The integration of AI with autonomous laboratories allows real‐time data analysis and closed‐loop optimization, accelerating material characterization and analysis. Despite challenges in data quality and model transparency, integration of AI with experimental workflows significantly advances materials science.",
      "citation_count": 1,
      "venue": "Materials Genome Engineering Advances",
      "url": "https://www.semanticscholar.org/paper/a599d58e4f0d20d57a6b071178419ade26d9ffbd",
      "doi": "10.1002/mgea.70036",
      "source": "semantic_scholar"
    },
    {
      "id": "403c98db731e0bc78d1db40cefbb0020b259bad1",
      "title": "The Role of Artificial Intelligence in Microstructural Characterization of Ferrous Materials: A Review of Tools, Findings, and Research Challenges",
      "authors": [
        "Naveed Anjum",
        "Suma",
        "M. Rakesh",
        "Rumana Anjum",
        "S. S. Chikkadevegowda",
        "B. Sandeep"
      ],
      "year": 2025,
      "abstract": "The microstructure of ferrous materials is complex, influenced by factors like composition, consistency, processing methods, and section size. Artificial Intelligence (AI) is becoming a key tool in materials characterization, improving the analysis and optimization of material properties. This review examines AI applications in materials science, focusing on methods like Machine Learning (ML), Deep Learning (DL), Artificial Neural Networks (ANN), and Generative Adversarial Networks (GAN) to analyze microstructures. These AI techniques show promise in advancing the study of ferrous materials but encounters difficulties like data quality and model interpretability, and integration with traditional methods. The paper highlights recent findings and discusses future directions for overcoming these limitations. While AI has great potential to transform materials science, further advancements in algorithms, data collection, and collaboration are needed to fully realize its benefits.\nMajor Findings: The study demonstrates that Machine Learning (ML) algorithms, particularly CNNs and ANNs, can effectively identify and predict complex microstructural phases in steel, such as pearlite, ferrite, and martensite. GANs offer a novel approach for segmenting microstructure images with high accuracy, even without labeled data, enhancing predictive capabilities for material behavior.",
      "citation_count": 1,
      "venue": "Journal of Mines, Metals and Fuels",
      "url": "https://www.semanticscholar.org/paper/403c98db731e0bc78d1db40cefbb0020b259bad1",
      "doi": "10.18311/jmmf/2025/48262",
      "source": "semantic_scholar"
    },
    {
      "id": "47554c83ea24c8e848406d752332e38ccf6a5648",
      "title": "AI/Machine Learning and Sol-Gel Derived Hybrid Materials: A Winning Coupling",
      "authors": [
        "A. Bifulco",
        "G. Malucelli"
      ],
      "year": 2025,
      "abstract": "Experimental research in the field of science and technology of polymeric materials and their hybrid organic-inorganic systems has been and will continue to be based on the execution of tests to establish robust structure-morphology-property-processing correlations. Although absolutely necessary, these tests are often time-consuming and require specific efforts; sometimes, they must be repeated to achieve a certain reproducibility and reliability. In this context, the introduction of methods like the Design of Experiments (DoEs) has made it possible to drastically reduce the number of experimental tests required for a complete characterization of a material system. However, this does not seem enough. Indeed, further improvements are being observed thanks to the introduction of a very recent approach based on the use of artificial intelligence (AI) through the exploitation of a “machine learning (ML)” strategy: this way, it is possible to “teach” AI how to use literature data already available (and even incomplete) for material systems similar to the one being explored to predict key parameters of this latter, minimizing the error while maximizing the reliability. This work aims to provide an overview of the current, new (and up-to-date) use of AI/ML strategies in the field of sol-gel-derived hybrid materials.",
      "citation_count": 1,
      "venue": "Molecules",
      "url": "https://www.semanticscholar.org/paper/47554c83ea24c8e848406d752332e38ccf6a5648",
      "doi": "10.3390/molecules30143043",
      "source": "semantic_scholar"
    },
    {
      "id": "eb72759a15ac237a28d3eea45ae2a01450d82b0a",
      "title": "Advancing Polymer Science and Energy Storage Solutions Through the Integration of Artificial Intelligence and Machine Learning: A Transformative Approach",
      "authors": [
        "T. Kopac"
      ],
      "year": 2025,
      "abstract": "Polymers play a pivotal role in advancing energy storage technologies because of their unique properties, including high conductivity, flexibility, and environmental stability. The integration of artificial intelligence (AI) and machine learning (ML) into polymer science has revolutionized the design, discovery, and optimization of polymeric materials, enabling the development of faster, cost-effective, and innovative solutions. This review explores the transformative impact of AI and ML in polymer science, focusing on their applications in polymer design, characterization, and energy storage. Key advancements include the accelerated discovery of materials, predictive modeling of polymer properties, and high-throughput screening of polymer candidates. This review highlights the strengths of AI and ML, including their ability to handle complex datasets, optimize multiproperty trade-offs, and uncover hidden relationships between structure and properties. However, challenges such as data limitations, model interpretability, and synthetic feasibility remain significant barriers to progress. The paper also identifies gaps in the literature, including the need for improved structural descriptors, expanded datasets, and the integration of physical principles into ML models. Future directions emphasize the development of sustainable polymers, generative design frameworks, and interdisciplinary collaboration to address pressing global challenges. By leveraging AI and ML, this work aims to accelerate the development of next-generation polymers for energy storage, fostering clean, efficient, and sustainable energy solutions.",
      "citation_count": 0,
      "venue": "Polymers",
      "url": "https://www.semanticscholar.org/paper/eb72759a15ac237a28d3eea45ae2a01450d82b0a",
      "doi": "10.3390/polym17243267",
      "source": "semantic_scholar"
    },
    {
      "id": "http://arxiv.org/abs/2508.03278v1",
      "title": "Artificial Intelligence and Generative Models for Materials Discovery -- A Review",
      "authors": [
        "Albertus Denny Handoko",
        "Riko I Made"
      ],
      "year": 2025,
      "abstract": "High throughput experimentation tools, machine learning (ML) methods, and open material databases are radically changing the way new materials are discovered. From the experimentally driven approach in the past, we are moving quickly towards the artificial intelligence (AI) driven approach, realizing the 'inverse design' capabilities that allow the discovery of new materials given the desired properties. This review aims to discuss different principles of AI-driven generative models that are applicable for materials discovery, including different materials representations available for this purpose. We will also highlight specific applications of generative models in designing new catalysts, semiconductors, polymers, or crystals while addressing challenges such as data scarcity, computational cost, interpretability, synthesizability, and dataset biases. Emerging approaches to overcome limitations and integrate AI with experimental workflows will be discussed, including multimodal models, physics informed architectures, and closed-loop discovery systems. This review aims to provide insights for researchers aiming to harness AI's transformative potential in accelerating materials discovery for sustainability, healthcare, and energy innovation.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2508.03278v1",
      "doi": null,
      "source": "arxiv"
    },
    {
      "id": "https://openalex.org/W4399873744",
      "title": "Different applications of machine learning approaches in materials science and engineering: Comprehensive review",
      "authors": [
        "Yan Cao",
        "Ali Taghvaie Nakhjiri",
        "Mahdi Ghadiri"
      ],
      "year": 2024,
      "abstract": null,
      "citation_count": 45,
      "venue": "Engineering Applications of Artificial Intelligence",
      "url": "https://doi.org/10.1016/j.engappai.2024.108783",
      "doi": "https://doi.org/10.1016/j.engappai.2024.108783",
      "source": "openalex"
    },
    {
      "id": "e7466bace7599abc53b6944b01492806dde26db8",
      "title": "The Future of Material Scientists in an Age of Artificial Intelligence",
      "authors": [
        "Ayman Maqsood",
        "Chen Chen",
        "T. J. Jacobsson"
      ],
      "year": 2024,
      "abstract": "Material science has historically evolved in tandem with advancements in technologies for characterization, synthesis, and computation. Another type of technology to add to this mix is machine learning (ML) and artificial intelligence (AI). Now increasingly sophisticated AI‐models are seen that can solve progressively harder problems across a variety of fields. From a material science perspective, it is indisputable that machine learning and artificial intelligence offer a potent toolkit with the potential to substantially accelerate research efforts in areas such as the development and discovery of new functional materials. Less clear is how to best harness this development, what new skill sets will be required, and how it may affect established research practices. In this paper, those question are explored with respect to increasingly more sophisticated ML/AI‐approaches. To structure the discussion, a conceptual framework of an AI‐ladder is introduced. This AI‐ladder ranges from basic data‐fitting techniques to more advanced functionalities such as semi‐autonomous experimentation, experimental design, knowledge generation, hypothesis formulation, and the orchestration of specialized AI modules as stepping‐stones toward general artificial intelligence. This ladder metaphor provides a hierarchical framework for contemplating the opportunities, challenges, and evolving skill sets required to stay competitive in the age of artificial intelligence.",
      "citation_count": 44,
      "venue": "Advancement of science",
      "url": "https://www.semanticscholar.org/paper/e7466bace7599abc53b6944b01492806dde26db8",
      "doi": "10.1002/advs.202401401",
      "source": "semantic_scholar"
    },
    {
      "id": "cab1e98c5377f07164e2a13c8e0c80f65868c28f",
      "title": "A snapshot review on soft materials assembly design utilizing machine learning methods",
      "authors": [
        "Maya M. Martirossyan",
        "Hongjin Du",
        "J. Dshemuchadse",
        "C. Du"
      ],
      "year": 2024,
      "abstract": "Since the surge of data in materials-science research and the advancement in machine learning methods, an increasing number of researchers are introducing machine learning techniques into the next generation of materials discovery, ranging from neural-network learned potentials to automated characterization techniques for experimental images. In this snapshot review, we first summarize the landscape of techniques for soft materials assembly design that do not employ machine learning or artificial intelligence and then discuss specific machine learning and artificial-intelligence-based methods that enhance the design pipeline, such as high-throughput crystal-structure characterization and the inverse design of building blocks for materials assembly and properties. Additionally, we survey the landscape of current developments of scientific software, especially in the context of their compatibility with traditional molecular-dynamics engines such as LAMMPS and HOOMD-blue.",
      "citation_count": 3,
      "venue": "MRS Advances",
      "url": "https://www.semanticscholar.org/paper/cab1e98c5377f07164e2a13c8e0c80f65868c28f",
      "doi": "10.1557/s43580-024-00852-x",
      "source": "semantic_scholar"
    },
    {
      "id": "4545ddb50249e3caa172f90081588ef355d87878",
      "title": "An Image-Driven Machine Learning Method for Microstructure Characterization in Metal Additive Manufacturing: Generative Adversarial Network",
      "authors": [
        "Z. Cao",
        "Y. Liu",
        "J. Kruzic",
        "X. Li"
      ],
      "year": 2024,
      "abstract": "The recent development of artificial intelligence especially machine learning technology has provided an emerging direction for solving microstructure representation and analysis in additive manufacturing. In this work, we introduce an advanced image-driven machine learning algorithm that offers an effective way to abstract the features in microstructure and generates high-resolution and large-size images that can represent the original counterparts. The evolution of the model and the potential application of the algorithm in material science are also discussed.",
      "citation_count": 0,
      "venue": "IOP Conference Series: Materials Science and Engineering",
      "url": "https://www.semanticscholar.org/paper/4545ddb50249e3caa172f90081588ef355d87878",
      "doi": "10.1088/1757-899X/1310/1/012015",
      "source": "semantic_scholar"
    },
    {
      "id": "http://arxiv.org/abs/2410.11896v1",
      "title": "Study on the Helpfulness of Explainable Artificial Intelligence",
      "authors": [
        "Tobias Labarta",
        "Elizaveta Kulicheva",
        "Ronja Froelian",
        "Christian Geißler",
        "Xenia Melman",
        "Julian von Klitzing"
      ],
      "year": 2024,
      "abstract": "Explainable Artificial Intelligence (XAI) is essential for building advanced machine learning-powered applications, especially in critical domains such as medical diagnostics or autonomous driving. Legal, business, and ethical requirements motivate using effective XAI, but the increasing number of different methods makes it challenging to pick the right ones. Further, as explanations are highly context-dependent, measuring the effectiveness of XAI methods without users can only reveal a limited amount of information, excluding human factors such as the ability to understand it. We propose to evaluate XAI methods via the user's ability to successfully perform a proxy task, designed such that a good performance is an indicator for the explanation to provide helpful information. In other words, we address the helpfulness of XAI for human decision-making. Further, a user study on state-of-the-art methods was conducted, showing differences in their ability to generate trust and skepticism and the ability to judge the rightfulness of an AI decision correctly. Based on the results, we highly recommend using and extending this approach for more objective-based human-centered user studies to measure XAI performance in an end-to-end fashion.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2410.11896v1",
      "doi": "10.1007/978-3-031-63803-9_16",
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2407.14559v1",
      "title": "Predicting Star Scientists in the Field of Artificial Intelligence: A Machine Learning Approach",
      "authors": [
        "Koosha Shirouyeh",
        "Andrea Schiffauerova",
        "Ashkan Ebadi"
      ],
      "year": 2024,
      "abstract": "Star scientists are highly influential researchers who have made significant contributions to their field, gained widespread recognition, and often attracted substantial research funding. They are critical for the advancement of science and innovation, and they have a significant influence on the transfer of knowledge and technology to industry. Identifying potential star scientists before their performance becomes outstanding is important for recruitment, collaboration, networking, or research funding decisions. Using machine learning techniques, this study proposes a model to predict star scientists in the field of artificial intelligence while highlighting features related to their success. Our results confirm that rising stars follow different patterns compared to their non-rising stars counterparts in almost all the early-career features. We also found that certain features such as gender and ethnic diversity play important roles in scientific collaboration and that they can significantly impact an author's career development and success. The most important features in predicting star scientists in the field of artificial intelligence were the number of articles, group discipline diversity, and weighted degree centrality. The proposed approach offers valuable insights for researchers, practitioners, and funding agencies interested in identifying and supporting talented researchers.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2407.14559v1",
      "doi": "10.3390/metrics2040022",
      "source": "arxiv"
    },
    {
      "id": "975c910a848bd3efdbec40c976d94cbee5a56dcc",
      "title": "Materials characterization: Can artificial intelligence be used to address reproducibility challenges?",
      "authors": [
        "Miu Lun Lau",
        "Abraham Burleigh",
        "Jeff Terry",
        "Min Long"
      ],
      "year": 2023,
      "abstract": "Material characterization techniques are widely used to characterize the physical and chemical properties of materials at the nanoscale and, thus, play central roles in material scientific discoveries. However, the large and complex datasets generated by these techniques often require significant human effort to interpret and extract meaningful physicochemical insights. Artificial intelligence (AI) techniques such as machine learning (ML) have the potential to improve the efficiency and accuracy of surface analysis by automating data analysis and interpretation. In this perspective paper, we review the current role of AI in surface analysis and discuss its future potential to accelerate discoveries in surface science, materials science, and interface science. We highlight several applications where AI has already been used to analyze surface analysis data, including the identification of crystal structures from XRD data, analysis of XPS spectra for surface composition, and the interpretation of TEM and SEM images for particle morphology and size. We also discuss the challenges and opportunities associated with the integration of AI into surface analysis workflows. These include the need for large and diverse datasets for training ML models, the importance of feature selection and representation, and the potential for ML to enable new insights and discoveries by identifying patterns and relationships in complex datasets. Most importantly, AI analyzed data must not just find the best mathematical description of the data, but it must find the most physical and chemically meaningful results. In addition, the need for reproducibility in scientific research has become increasingly important in recent years. The advancement of AI, including both conventional and the increasing popular deep learning, is showing promise in addressing those challenges by enabling the execution and verification of scientific progress. By training models on large experimental datasets and providing automated analysis and data interpretation, AI can help to ensure that scientific results are reproducible and reliable. Although integration of knowledge and AI models must be considered for the transparency and interpretability of models, the incorporation of AI into the data collection and processing workflow will significantly enhance the efficiency and accuracy of various surface analysis techniques and deepen our understanding at an accelerated pace.",
      "citation_count": 13,
      "venue": "Journal of Vacuum Science &amp; Technology A",
      "url": "https://www.semanticscholar.org/paper/975c910a848bd3efdbec40c976d94cbee5a56dcc",
      "doi": "10.1116/6.0002809",
      "source": "semantic_scholar"
    },
    {
      "id": "7ca2dbb2557b4834744cb9f46617ddafaa82c8a5",
      "title": "Artificial Intelligence for Materials Discovery, Development, and Optimization.",
      "authors": [
        "Benediktus Madika",
        "Aditi Saha",
        "Chaeyul Kang",
        "Batzorig Buyantogtokh",
        "Joshua Agar",
        "Christopher M Wolverton",
        "Peter W. Voorhees",
        "Peter B. Littlewood",
        "Sergei V. Kalinin",
        "Seungbum Hong"
      ],
      "year": 2025,
      "abstract": null,
      "citation_count": 39,
      "venue": "ACS Nano",
      "url": "https://www.semanticscholar.org/paper/7ca2dbb2557b4834744cb9f46617ddafaa82c8a5",
      "doi": "10.1021/acsnano.5c04200",
      "source": "semantic_scholar"
    },
    {
      "id": "https://openalex.org/W2259938310",
      "title": "An integrated encyclopedia of DNA elements in the human genome",
      "authors": [
        "Sylvain Foissac"
      ],
      "year": 2012,
      "abstract": null,
      "citation_count": 18812,
      "venue": "Nature",
      "url": "https://doi.org/10.1038/nature11247",
      "doi": "https://doi.org/10.1038/nature11247",
      "source": "openalex"
    },
    {
      "id": "http://arxiv.org/abs/2104.13155v2",
      "title": "Watershed of Artificial Intelligence: Human Intelligence, Machine Intelligence, and Biological Intelligence",
      "authors": [
        "Li Weigang",
        "Liriam Enamoto",
        "Denise Leyi Li",
        "Geraldo Pereira Rocha Filho"
      ],
      "year": 2021,
      "abstract": "This article reviews the \"Once learning\" mechanism that was proposed 23 years ago and the subsequent successes of \"One-shot learning\" in image classification and \"You Only Look Once - YOLO\" in objective detection. Analyzing the current development of Artificial Intelligence (AI), the proposal is that AI should be clearly divided into the following categories: Artificial Human Intelligence (AHI), Artificial Machine Intelligence (AMI), and Artificial Biological Intelligence (ABI), which will also be the main directions of theory and application development for AI. As a watershed for the branches of AI, some classification standards and methods are discussed: 1) Human-oriented, machine-oriented, and biological-oriented AI R&D; 2) Information input processed by Dimensionality-up or Dimensionality-reduction; 3) The use of one/few or large samples for knowledge learning.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2104.13155v2",
      "doi": null,
      "source": "arxiv"
    },
    {
      "id": "https://openalex.org/W3100445615",
      "title": "Emerging materials intelligence ecosystems propelled by machine learning",
      "authors": [
        "Rohit Batra",
        "Le Song",
        "Rampi Ramprasad"
      ],
      "year": 2020,
      "abstract": null,
      "citation_count": 343,
      "venue": "Nature Reviews Materials",
      "url": "https://doi.org/10.1038/s41578-020-00255-y",
      "doi": "https://doi.org/10.1038/s41578-020-00255-y",
      "source": "openalex"
    },
    {
      "id": "http://arxiv.org/abs/2306.04338v1",
      "title": "Changing Data Sources in the Age of Machine Learning for Official Statistics",
      "authors": [
        "Cedric De Boom",
        "Michael Reusens"
      ],
      "year": 2023,
      "abstract": "Data science has become increasingly essential for the production of official statistics, as it enables the automated collection, processing, and analysis of large amounts of data. With such data science practices in place, it enables more timely, more insightful and more flexible reporting. However, the quality and integrity of data-science-driven statistics rely on the accuracy and reliability of the data sources and the machine learning techniques that support them. In particular, changes in data sources are inevitable to occur and pose significant risks that are crucial to address in the context of machine learning for official statistics.\n  This paper gives an overview of the main risks, liabilities, and uncertainties associated with changing data sources in the context of machine learning for official statistics. We provide a checklist of the most prevalent origins and causes of changing data sources; not only on a technical level but also regarding ownership, ethics, regulation, and public perception. Next, we highlight the repercussions of changing data sources on statistical reporting. These include technical effects such as concept drift, bias, availability, validity, accuracy and completeness, but also the neutrality and potential discontinuation of the statistical offering. We offer a few important precautionary measures, such as enhancing robustness in both data sourcing and statistical techniques, and thorough monitoring. In doing so, machine learning-based official statistics can maintain integrity, reliability, consistency, and relevance in policy-making, decision-making, and public discourse.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2306.04338v1",
      "doi": null,
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2002.04803v2",
      "title": "Machine Learning in Python: Main developments and technology trends in data science, machine learning, and artificial intelligence",
      "authors": [
        "Sebastian Raschka",
        "Joshua Patterson",
        "Corey Nolet"
      ],
      "year": 2020,
      "abstract": "Smarter applications are making better use of the insights gleaned from data, having an impact on every industry and research discipline. At the core of this revolution lies the tools and the methods that are driving it, from processing the massive piles of data generated each day to learning from and taking useful action. Deep neural networks, along with advancements in classical ML and scalable general-purpose GPU computing, have become critical components of artificial intelligence, enabling many of these astounding breakthroughs and lowering the barrier to adoption. Python continues to be the most preferred language for scientific computing, data science, and machine learning, boosting both performance and productivity by enabling the use of low-level libraries and clean high-level APIs. This survey offers insight into the field of machine learning with Python, taking a tour through important topics to identify some of the core hardware and software paradigms that have enabled it. We cover widely-used libraries and concepts, collected together for holistic comparison, with the goal of educating the reader and driving the field of Python machine learning forward.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2002.04803v2",
      "doi": null,
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2304.02381v2",
      "title": "Physics-Inspired Interpretability Of Machine Learning Models",
      "authors": [
        "Maximilian P Niroomand",
        "David J Wales"
      ],
      "year": 2023,
      "abstract": "The ability to explain decisions made by machine learning models remains one of the most significant hurdles towards widespread adoption of AI in highly sensitive areas such as medicine, cybersecurity or autonomous driving. Great interest exists in understanding which features of the input data prompt model decision making. In this contribution, we propose a novel approach to identify relevant features of the input data, inspired by methods from the energy landscapes field, developed in the physical sciences. By identifying conserved weights within groups of minima of the loss landscapes, we can identify the drivers of model decision making. Analogues to this idea exist in the molecular sciences, where coordinate invariants or order parameters are employed to identify critical features of a molecule. However, no such approach exists for machine learning loss landscapes. We will demonstrate the applicability of energy landscape methods to machine learning models and give examples, both synthetic and from the real world, for how these methods can help to make models more interpretable.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2304.02381v2",
      "doi": null,
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2201.12150v2",
      "title": "Learning Curves for Decision Making in Supervised Machine Learning: A Survey",
      "authors": [
        "Felix Mohr",
        "Jan N. van Rijn"
      ],
      "year": 2022,
      "abstract": "Learning curves are a concept from social sciences that has been adopted in the context of machine learning to assess the performance of a learning algorithm with respect to a certain resource, e.g., the number of training examples or the number of training iterations. Learning curves have important applications in several machine learning contexts, most notably in data acquisition, early stopping of model training, and model selection. For instance, learning curves can be used to model the performance of the combination of an algorithm and its hyperparameter configuration, providing insights into their potential suitability at an early stage and often expediting the algorithm selection process. Various learning curve models have been proposed to use learning curves for decision making. Some of these models answer the binary decision question of whether a given algorithm at a certain budget will outperform a certain reference performance, whereas more complex models predict the entire learning curve of an algorithm. We contribute a framework that categorises learning curve approaches using three criteria: the decision-making situation they address, the intrinsic learning curve question they answer and the type of resources they use. We survey papers from the literature and classify them into this framework.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2201.12150v2",
      "doi": "10.1007/s10994-024-06619-7",
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2304.04780v1",
      "title": "A Review on Explainable Artificial Intelligence for Healthcare: Why, How, and When?",
      "authors": [
        "Subrato Bharati",
        "M. Rubaiyat Hossain Mondal",
        "Prajoy Podder"
      ],
      "year": 2023,
      "abstract": "Artificial intelligence (AI) models are increasingly finding applications in the field of medicine. Concerns have been raised about the explainability of the decisions that are made by these AI models. In this article, we give a systematic analysis of explainable artificial intelligence (XAI), with a primary focus on models that are currently being used in the field of healthcare. The literature search is conducted following the preferred reporting items for systematic reviews and meta-analyses (PRISMA) standards for relevant work published from 1 January 2012 to 02 February 2022. The review analyzes the prevailing trends in XAI and lays out the major directions in which research is headed. We investigate the why, how, and when of the uses of these XAI models and their implications. We present a comprehensive examination of XAI methodologies as well as an explanation of how a trustworthy AI can be derived from describing AI models for healthcare fields. The discussion of this work will contribute to the formalization of the XAI field.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2304.04780v1",
      "doi": "10.1109/TAI.2023.3266418",
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2110.01831v1",
      "title": "The Artificial Scientist: Logicist, Emergentist, and Universalist Approaches to Artificial General Intelligence",
      "authors": [
        "Michael Timothy Bennett",
        "Yoshihiro Maruyama"
      ],
      "year": 2021,
      "abstract": "We attempt to define what is necessary to construct an Artificial Scientist, explore and evaluate several approaches to artificial general intelligence (AGI) which may facilitate this, conclude that a unified or hybrid approach is necessary and explore two theories that satisfy this requirement to some degree.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2110.01831v1",
      "doi": "10.1007/978-3-030-93758-4_6",
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2110.01835v1",
      "title": "Compression, The Fermi Paradox and Artificial Super-Intelligence",
      "authors": [
        "Michael Timothy Bennett"
      ],
      "year": 2021,
      "abstract": "The following briefly discusses possible difficulties in communication with and control of an AGI (artificial general intelligence), building upon an explanation of The Fermi Paradox and preceding work on symbol emergence and artificial general intelligence. The latter suggests that to infer what someone means, an agent constructs a rationale for the observed behaviour of others. Communication then requires two agents labour under similar compulsions and have similar experiences (construct similar solutions to similar tasks). Any non-human intelligence may construct solutions such that any rationale for their behaviour (and thus the meaning of their signals) is outside the scope of what a human is inclined to notice or comprehend. Further, the more compressed a signal, the closer it will appear to random noise. Another intelligence may possess the ability to compress information to the extent that, to us, their signals would appear indistinguishable from noise (an explanation for The Fermi Paradox). To facilitate predictive accuracy an AGI would tend to more compressed representations of the world, making any rationale for their behaviour more difficult to comprehend for the same reason. Communication with and control of an AGI may subsequently necessitate not only human-like compulsions and experiences, but imposed cognitive impairment.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2110.01835v1",
      "doi": "10.1007/978-3-030-93758-4_5",
      "source": "arxiv"
    },
    {
      "id": "http://arxiv.org/abs/2006.16189v4",
      "title": "DOME: Recommendations for supervised machine learning validation in biology",
      "authors": [
        "Ian Walsh",
        "Dmytro Fishman",
        "Dario Garcia-Gasulla",
        "Tiina Titma",
        "Gianluca Pollastri",
        "The ELIXIR Machine Learning focus group",
        "Jen Harrow",
        "Fotis E. Psomopoulos",
        "Silvio C. E. Tosatto"
      ],
      "year": 2020,
      "abstract": "Modern biology frequently relies on machine learning to provide predictions and improve decision processes. There have been recent calls for more scrutiny on machine learning performance and possible limitations. Here we present a set of community-wide recommendations aiming to help establish standards of supervised machine learning validation in biology. Adopting a structured methods description for machine learning based on data, optimization, model, evaluation (DOME) will aim to help both reviewers and readers to better understand and assess the performance and limitations of a method or outcome. The recommendations are formulated as questions to anyone wishing to pursue implementation of a machine learning algorithm. Answers to these questions can be easily included in the supplementary material of published papers.",
      "citation_count": 0,
      "venue": "arXiv",
      "url": "http://arxiv.org/abs/2006.16189v4",
      "doi": null,
      "source": "arxiv"
    }
  ]
}

--- 아이디어 목록 (raw_ideas.json) ---

[
  {
    "title": "Physics-Informed GAN for Materials",
    "motivation": "Current generative models for materials design suffer from mode collapse and lack synthesizability guarantees (Gap #3, confidence 0.85). GANs generate structurally plausible materials but violate thermodynamic constraints and charge neutrality, leading to 70%+ failure rates in experimental validation. Integrating physics-based loss functions with adversarial training could reduce invalid designs by 50-60% while maintaining generative diversity, directly addressing the insufficient synthesizability verification gap identified in closed-loop systems.",
    "methodology": "The architecture combines a conditional GAN backbone with physics-informed discriminators. Generator takes compositional/structural embeddings and produces crystal structures. Three discriminators operate in parallel: (1) adversarial discriminator for realism, (2) thermodynamic discriminator enforcing Gibbs free energy constraints via DFT-calculated formation energies, (3) symmetry discriminator verifying space group consistency. Training uses weighted multi-objective loss: L_total = L_GAN + λ_thermo*L_thermo + λ_sym*L_sym where λ_thermo increases during training (curriculum learning). Post-generation filtering applies Pauling's rules and bond valence sum checks. The thermodynamic discriminator is pretrained on Materials Project data (150K+ structures with computed formation energies) before adversarial training.",
    "expected_contribution": "This work provides: (1) First integration of thermodynamic constraints into generative materials design via multi-discriminator architecture, (2) 50-60% reduction in physically invalid generated structures compared to vanilla GANs, (3) Automated synthesizability scoring reaching 85%+ agreement with expert chemists on benchmark test set, (4) Pretrained physics discriminators enabling transfer to data-scarce materials systems. Establishes feasible path toward experimental closed-loop materials discovery.",
    "source_llm": [
      "claude"
    ]
  },
  {
    "title": "Multi-Scale Graph Transformer",
    "motivation": "Existing graph neural networks cannot capture multi-scale relationships from atomic to macroscopic properties (Gap #4, confidence 0.80). Current GNN architectures are limited to single-scale message passing, failing on properties like fracture toughness that depend on grain boundaries (microscale) and crystallographic texture (macroscale). Vision transformers have successfully captured hierarchical features in images, but remain underexplored for materials graphs. Adapting hierarchical attention mechanisms to multi-scale materials representations could enable 20-30% improved prediction accuracy for structure-property relationships across scales.",
    "methodology": "The model uses hierarchical graph coarsening with transformer attention at each scale. Input: atomic structure graph with node features (element, oxidation state) and edge features (bond type, distance). Architecture: (1) Atomic-scale GNN encoder (3 layers, message passing on full graph), (2) Coarsening operation aggregating atoms into grains using Voronoi tessellation or k-means clustering, (3) Grain-scale transformer (4 attention heads capturing grain boundary interactions), (4) Second coarsening to macroscale patches, (5) Macroscale transformer (6 heads for long-range texture), (6) Readout layer concatenating multi-scale embeddings. Training uses supervised loss on target properties plus auxiliary losses enforcing scale consistency (L_consistency penalizes contradictory predictions across scales). Attention weights provide interpretability showing which scales dominate each property prediction.",
    "expected_contribution": "This work provides: (1) First hierarchical graph architecture explicitly modeling atomic, grain, and macroscale interactions for materials, (2) 15-25% improved prediction accuracy on mechanical properties (elastic moduli, hardness, toughness) on Materials Project + AFLOW benchmarks, (3) Interpretable attention maps revealing scale-dependent structure-property mechanisms, (4) Unified framework applicable to polycrystalline metals, ceramics, and composites. Bridges the multi-scale modeling gap without expensive concurrent simulations.",
    "source_llm": [
      "claude"
    ]
  },
  {
    "title": "Self-Supervised Microstructure Learning",
    "motivation": "Deep learning for microstructure characterization requires extensive labeled datasets, which are expensive to generate via expert annotation (Gap #1, confidence 0.95). CNNs for grain segmentation and phase identification need 5000+ labeled images per material system. Contrastive self-supervised learning has reduced labeling requirements by 80% in medical imaging through pretraining on unlabeled data, but remains unexplored for materials microscopy. Adapting contrastive pretraining with microstructure-specific augmentations could enable accurate characterization with only 500-1000 labeled images per system.",
    "methodology": "Two-stage training framework. Stage 1 (self-supervised pretraining): Encoder network (ResNet-50 backbone) processes unlabeled SEM/optical microscopy images. Augmentation pipeline generates view pairs via rotation (90° increments preserving crystal symmetry), brightness/contrast adjustment (simulating imaging conditions), elastic deformation (modeling sample preparation artifacts), and local masking. Contrastive loss (InfoNCE, τ=0.05) maximizes agreement between augmented views while separating different images. Batch size 512, training on 50K+ unlabeled images from materials databases. Stage 2 (supervised fine-tuning): Attach segmentation head (U-Net decoder) and train on small labeled set (500-1000 images) for grain boundary detection, phase identification, or porosity quantification. Learning rate 10x lower than pretraining.",
    "expected_contribution": "This work provides: (1) First application of contrastive self-supervised learning to materials microstructure analysis, (2) 70-80% reduction in labeled data requirements while maintaining 90%+ segmentation accuracy on UHCSDB benchmark, (3) Microstructure-aware augmentation strategies preserving crystallographic symmetries and material-specific features, (4) Pretrained encoder enabling rapid deployment to new material systems (ceramics, alloys, polymers) with minimal labeling. Democratizes AI-driven microstructure characterization for labs without large annotation budgets.",
    "source_llm": [
      "claude"
    ]
  },
  {
    "title": "Active Learning Spectroscopy",
    "motivation": "High-throughput screening with active learning converges slowly due to suboptimal acquisition functions that ignore spectroscopic measurement costs and instrument variability. Current batch selection treats all measurements equally, but XRD scans take 30 minutes while Raman takes 2 minutes, and different instruments have varying noise levels. Acquisition functions incorporating measurement cost, uncertainty, and instrument reliability could accelerate discovery by 3-5x by prioritizing informative, efficient measurements. This addresses both slow convergence and instrument variability limitations in AI-enhanced spectroscopic analysis.",
    "methodology": "Multi-fidelity Bayesian optimization framework for spectroscopic materials screening. Model: ensemble of Gaussian processes predicting target property (e.g., bandgap, catalytic activity) from spectroscopic features (XRD peaks, Raman shifts, XPS binding energies). Each GP variant trained on different spectroscopy types with fidelity-dependent noise models capturing instrument precision. Acquisition function: α(x,m) = EI(x) * I(x,m) / [Cost(m) * σ_instrument(m)] where EI is expected improvement, I is information gain, Cost is measurement time, σ_instrument is instrument noise for method m. At each iteration: (1) Acquisition function proposes next sample and spectroscopy method, (2) Perform measurement, (3) Update GP ensemble with new data point, (4) Retrain if prediction uncertainty exceeds threshold. Real-time integration via MQTT protocol connecting Python optimization loop to instrument control software.",
    "expected_contribution": "This work provides: (1) First cost-aware, multi-fidelity active learning framework for spectroscopic materials discovery explicitly modeling measurement economics, (2) 3-5x faster convergence to target materials (reaching 95% of optimal performance with 40-50% fewer measurements) on battery electrolyte and photocatalyst discovery case studies, (3) Instrument-aware uncertainty quantification improving prediction reliability by 25-30% in multi-lab validation, (4) Open-source software enabling real-time closed-loop experiments at synchrotron and lab-scale facilities.",
    "source_llm": [
      "claude"
    ]
  },
  {
    "title": "Beyond Black-Box AI in Materials",
    "motivation": "Current deep learning models for materials prediction (GNNs, CNNs) achieve high accuracy but remain opaque, preventing scientists from extracting physical principles. This creates a reproducibility crisis: models trained on Dataset A fail on Dataset B due to hidden confounds (synthesis conditions, measurement artifacts). Interpretability is not a 'nice-to-have' but essential for scientific validity and trust.",
    "methodology": "Develop physics-constrained neural architectures that embed conservation laws (mass, energy, charge) and symmetries (translational, rotational) as hard constraints in the model structure. Use symbolic regression layers to extract closed-form equations from learned representations. Validate by: (1) ablation studies showing physics constraints improve out-of-distribution generalization, (2) comparing extracted equations against known physical laws (Vegard's law, Hall-Petch relation), (3) case studies where domain experts use model insights to design new experiments.",
    "expected_contribution": "Demonstrates that physics-informed AI achieves better generalization with 40% less training data. Provides interpretable equations linking microstructure features to properties, enabling knowledge transfer across material systems and reducing reliance on large labeled datasets.",
    "source_llm": [
      "codex"
    ]
  },
  {
    "title": "Adversarial Synthesizability Filter",
    "motivation": "Generative models (GANs, VAEs, diffusion models) produce chemically valid but practically useless materials—structures that violate thermodynamic stability or require unattainable synthesis conditions. Current approaches validate post-hoc using DFT, wasting 90%+ of generated candidates. The root problem: generative models optimize for data likelihood, not experimental feasibility. Inverse design without synthesizability is computational fiction.",
    "methodology": "Construct a dual-model framework: (1) a generator proposing materials, (2) an adversarial synthesizability critic trained on experimental success/failure records (literature mining + lab databases). The critic evaluates formation energy barriers, precursor availability, and processing window feasibility. Use reinforcement learning where the reward function combines target property score and synthesizability probability. Validate by synthesizing top-10 generated candidates in wet-lab collaborations and comparing success rates against baseline GAN outputs.",
    "expected_contribution": "Increases experimental realization rate from <10% to >60% for AI-designed materials. Establishes a benchmark dataset of 50K+ synthesis attempts (success/failure labels) to train future critics. Shifts generative materials AI from computational exercises to actionable experimental guidance.",
    "source_llm": [
      "codex"
    ]
  },
  {
    "title": "Multi-Scale Causal Inference Chain",
    "motivation": "Materials properties emerge from atomic-to-macro causality, but current AI treats each scale independently. Atomic simulations (DFT, MD) don't scale; continuum models ignore microstructure. Bridging scales via manual feature engineering is brittle and non-generalizable. The fundamental issue: existing frameworks model correlations, not causal mechanisms. Without causality, predictions fail when processing conditions change.",
    "methodology": "Build a hierarchical causal graph where nodes represent scales (atomic bonding → grain structure → mechanical properties) and edges are learned causal relationships using structural causal models (SCMs). Train scale-specific encoders (GNN for atoms, CNN for microstructures, FEM-surrogate for continuum) then learn causal transitions via interventional data (e.g., varying annealing temperature). Use do-calculus to estimate interventional distributions. Validate by: (1) predicting property changes under process interventions, (2) comparing against controlled experiments where processing variables are systematically varied, (3) counterfactual reasoning tests ('what if we doubled grain size?').",
    "expected_contribution": "Enables 'what-if' scenario planning for materials processing with 80%+ accuracy on interventional queries. Provides a unified framework reducing the need for expensive multi-scale simulations. Opens path to automated process optimization where AI predicts optimal processing routes from target property specifications.",
    "source_llm": [
      "codex"
    ]
  },
  {
    "title": "Chemical Type Systems",
    "motivation": "Generative models for materials (Trend #3) frequently propose chemically plausible but synthetically inaccessible candidates (Gap #3, confidence 0.85). This mirrors the 'hallucination' problem in code generation before static analysis. Program synthesis and formal verification communities have solved this using type systems and SMT solvers to guarantee correctness by construction. Materials science treats synthesis as optimization, but it should be treated as compilation where reaction rules define the valid transition semantics.",
    "methodology": "We introduce a 'Chemical Type Theory' where: (1) Precursors are typed variables, (2) Reaction conditions are state transitions, and (3) Synthesis pathways are proofs. We adapt Neuro-symbolic Program Synthesis (NSPS) techniques: a Graph Neural Network (Methodology #3) proposes a molecular 'sketch' (partial program), and a symbolic solver (Z3/CVC5) completes it using a library of reaction 'functions' encoded as logical constraints. If the solver cannot find a valid proof (synthesis path), the candidate is rejected *before* any experiment. This replaces heuristic filters with formal guarantees of synthesizability based on known chemistry.",
    "expected_contribution": "This work provides: (1) First rigorous application of formal verification methods to chemical synthesis planning. (2) Replaces 'black-box' generative models with 'correct-by-construction' synthesis compilers. (3) Reduces experimental failure rates by mathematically guaranteeing that proposed materials satisfy reaction constraints. (4) Bridges the gap between Computational Chemistry and Programming Language Theory (PLT).",
    "source_llm": [
      "gemini"
    ]
  },
  {
    "title": "Causal Microstructure Graphs",
    "motivation": "Current microstructure analysis relies heavily on CNNs (Methodology #1) which capture texture correlations but fail to explain *causal* mechanisms (Gap #2, confidence 0.90). This is analogous to diagnosing diseases based solely on symptoms without understanding pathology. The fields of Epidemiology and Econometrics utilize Structural Causal Models (SCMs) and 'do-calculus' to distinguish correlation from causation. Applying this to materials allows us to ask counterfactual questions ('What if we lowered the cooling rate?') without new experiments, addressing data scarcity (Gap #1).",
    "methodology": "We propose 'Causal Microstructure Discovery' by mapping: (1) Processing parameters ↔ Instrumental Variables (IV), (2) Microstructural features ↔ Mediators, (3) Material properties ↔ Outcomes. Instead of standard supervised learning, we build a Directed Acyclic Graph (DAG) representing the physical hierarchy. We employ Causal Representation Learning (CRL) to disentangle independent factors of variation in microstructure images (e.g., grain size vs. precipitate density). The model is trained not just to predict properties, but to predict the *effect of interventions*, validated against physics-based simulations (e.g., phase field models) acting as the 'ground truth' causal mechanism.",
    "expected_contribution": "This work provides: (1) Shifts materials AI from correlation-based curve fitting to causal mechanism discovery. (2) Enables 'counterfactual reasoning' for material optimization, reducing the need for trial-and-error experiments. (3) Provides interpretable 'causal graphs' that domain experts can validate against physical theory. (4) Imports robust statistical machinery from Econometrics into Materials Informatics.",
    "source_llm": [
      "gemini"
    ]
  },
  {
    "title": "Federated Material Ecosystems",
    "motivation": "Data scarcity (Gap #1) is the primary bottleneck in materials AI, yet institutions hoard data due to IP concerns. This mirrors the challenge in medical imaging (patient privacy). The healthcare AI community has adopted Federated Learning (FL) to train models across hospitals without sharing raw data. Materials science ecosystems (Trend #4) are currently centralized and siloed. Adopting FL would allow competing companies and labs to collaboratively train massive foundation models on private experimental logs without revealing proprietary formulations or process secrets.",
    "methodology": "We design a 'Privacy-Preserving Materials Consortium' framework. We map: (1) Lab-specific synthesis logs ↔ Local patient records, (2) Proprietary process parameters ↔ Private gradients. We utilize Split Learning and Differential Privacy (DP) adapted for continuous regression tasks common in materials (vs. classification in med). A central 'Global Model' aggregates weight updates from local GNNs (Methodology #3) trained on private datasets. To handle the 'non-IID' nature of materials data (labs specialize in different materials), we employ Meta-Learning algorithms (MAML) to personalize the global model for local domains.",
    "expected_contribution": "This work provides: (1) Unlocks global scale data access for materials science without compromising IP, solving the 'small data' problem. (2) Adapts medical privacy technologies to industrial trade secrets. (3) Enables the creation of 'General Purpose Material Foundation Models' that no single entity could train alone. (4) Establishes a technical protocol for pre-competitive collaboration in the chemical industry.",
    "source_llm": [
      "gemini"
    ]
  }
]