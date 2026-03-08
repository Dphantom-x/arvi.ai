The 2026 Master Prompt Engineering Codex
The Maturation of Artificial Intelligence Orchestration
The landscape of artificial intelligence integration has undergone a permanent architectural shift. By the year 2026, the discipline historically colloquially known as "prompt engineering"—once characterized by the search for syntactic hacks, emotional stimuli, and heuristic phrasing to coax coherent responses from brittle models—has evolved into a rigorous, deterministic system of cognitive orchestration.1 Modern frontier models, possessing advanced intent recognition and native reasoning capabilities, have rendered rudimentary prompt manipulation obsolete.1 The optimization bottleneck has successfully moved up the technological stack, transforming prompt engineering from an art form into a formal branch of systems architecture.2
The focus of modern systems development now centers on asserting deterministic control over probabilistic generative engines. This paradigm demands structured behavioral boundaries, explicit cognitive routing, and systematic output verification.3 As autonomous systems replace single-turn conversational chatbots, the instruction layer dictates the operational parameters for agents capable of executing multi-step planning, utilizing external toolchains, and operating continuously within complex enterprise environments.1 The modern AI architect does not merely write instructions; the architect designs the entire cognitive and contextual environment in which the model operates.1
This codex serves as the definitive, exhaustive manual for the modern AI architect and context engineer. It synthesizes the prevailing structural frameworks, cognitive prompting paradigms, and context engineering standards required to govern state-of-the-art models, with a specific focus on the Gemini 3.1 Pro architecture. Furthermore, it provides concrete implementation strategies for orchestrating agentic workflows within advanced environments such as the Google Antigravity Integrated Development Environment (IDE), and establishes the foundational protocols for evaluation-driven prompt development, known industry-wide as PromptOps.10
The Epistemological Shift: Prompt Engineering vs. Context Engineering
To construct robust, enterprise-grade AI architectures, it is mandatory to delineate the functional boundary between prompt engineering and context engineering. While the two disciplines are inextricably linked within the deployment pipeline, they govern fundamentally different dimensions of the machine learning inference process.9
Defining the Two Disciplines
Prompt engineering is defined as the systematic design of the instruction layer.9 It dictates the model's persona, its operational constraints, the cognitive frameworks it must employ, and the exact schema of its expected output.14 It is the explicit interface through which human intent is translated into machine-executable parameters.4 Prompt engineering optimizes a single interaction, focusing on clarity, ambiguity reduction, and goal alignment.14
Context engineering, conversely, is the dynamic curation, filtering, and management of the model's information environment.9 The largest models available in 2026, such as the Gemini 3 series, boast massive context windows capable of holding up to one million tokens or more.17 However, providing an abundance of space does not equate to infinite attention capability. When models are overloaded with unstructured, highly dense, or irrelevant text, they suffer from "context rot" and a phenomenon known as the "Lost in the Middle" effect.9 In these scenarios, the transformer's attention mechanism struggles to identify high-signal tokens, leading to degraded reasoning, hallucinations, and ignored instructions.9
Therefore, context engineering involves the algorithmic filtering, progressive disclosure, and state management of the data passed to the model during inference.16 The discipline asks not how to instruct the model, but what precise information payload is minimally necessary and completely sufficient for the model to execute the instruction reliably.9 It shifts the mindset from static text input to dynamic memory management.9
The Model Context Protocol (MCP) Standard
The standardization of context engineering has been catalyzed by the universal adoption of the Model Context Protocol (MCP). Introduced by Anthropic in late 2024 and fully integrated into the enterprise software ecosystem by 2026, MCP functions as the "USB-C" of artificial intelligence integrations.23
Prior to the establishment of MCP, connecting a large language model to an external database, a local file system, an enterprise API, or a version control system required bespoke "glue code".25 This resulted in a highly brittle $N \times M$ integration matrix, where every combination of a new model and a new tool required custom engineering.26 MCP resolves this systemic bottleneck by providing a universal, open-source, client-server architecture utilizing JSON-RPC 2.0 messages.23
The architecture consists of three primary components:
The MCP Host: The runtime environment where the LLM operates, such as an IDE (e.g., Google Antigravity or Cursor) or a conversational AI interface.23
The MCP Client: The internal routing mechanism located within the host that converts user requests into the standardized protocol and negotiates with servers.23
The MCP Server: A standardized, isolated wrapper built around external data sources or tools (e.g., PostgreSQL databases, Slack, Google Drive) that exposes its capabilities, resources, and pre-configured prompts to the client.23
By leveraging MCP, prompt engineering practices have fundamentally altered. Prompts no longer need to contain massive, hardcoded data pipelines. Instead, prompt engineering in an MCP-enabled environment focuses on instructing the agent on when and how to invoke standardized MCP tools to dynamically retrieve its own context.28 This architecture allows for "progressive disclosure," where the agent pulls in context layer by layer only as its reasoning engine dictates a need for it, drastically reducing token consumption and preventing context rot.32
Security Imperatives in Context Engineering
The shift toward MCP and agentic tool use introduces novel security vectors that must be mitigated at the prompt and context level. Because MCP allows agents to perform arbitrary code execution and query live databases, the implicit trust model of older chatbots is obsolete.34
The primary vulnerability is Prompt Injection and Context Manipulation via compromised resources.36 An attacker can embed malicious instructions within a seemingly benign web page, support ticket, or database row.35 When the MCP server retrieves this data and injects it into the model's context window, the model may interpret the malicious payload as a high-priority system command, potentially leading to unauthorized tool invocation, data exfiltration, or resource theft.34
To secure these systems, context engineers must implement strict boundaries. This involves utilizing XML tagging to hardcode the separation between instructions and retrieved data, enforcing "Least Privilege" access on all MCP servers, and implementing "Human-in-the-Loop" approval workflows for any destructive or sensitive tool calls.24
Core Structural Frameworks for Production Prompts
The transition from ad-hoc querying to production-grade AI deployment requires standardized prompt architectures. These frameworks ensure that all necessary operational dimensions are explicitly defined, minimizing the probability of model drift, enforcing tone, and guaranteeing parseable outputs.2 The deployment of structural frameworks treats prompt design as a composable engineering discipline rather than a literary exercise.4
The RISEN Framework
The RISEN framework is an execution-oriented architecture optimized for tasks requiring sequential logic, strict formatting, and highly technical outputs.22 It prevents the model from generating generalized, unfocused text by enforcing a granular, step-by-step operational mandate.39
Role (R): Establishes the specific persona, expertise level, and operational perspective. Defining the role shifts the model's latent space activations toward a specific domain vocabulary (e.g., "Act as a Senior Python Developer specializing in concurrent web scraping" yields vastly different syntactic structures than "Act as a helpful coding assistant").39
Instruction (I): The primary imperative command detailing the exact core task to be accomplished. This must be a specific action verb.39
Steps (S): The sequential algorithm the model must follow to reach the conclusion. Breaking a task into numbered micro-steps prevents the model from skipping vital analytical phases or jumping straight to a final answer without required computation.40
End Goal / Expectation (E): A precise definition of what constitutes a successful completion of the task. This defines the success criteria against which the model should evaluate its own output.41
Narrowing / Nuance (N): The application of negative constraints. This defines what the model must not do (e.g., "Do not use external libraries," "No exaggerated marketing claims"), alongside strict formatting boundaries and length limits.39
The COSTAR Framework
The COSTAR framework is predominantly utilized for tasks requiring nuanced tonal alignment, complex audience targeting, and business-logic synthesis.2 It acts as a comprehensive design system for content generation, forcing the prompt engineer to specify every dimension of the communication.4
Context (C): The background landscape, preconditions, and environmental variables surrounding the request. This grounds the model in the specific reality of the task.45
Objective (O): The singular, measurable goal the output must achieve. This directs the attention mechanism to prioritize goal-oriented token generation.45
Style (S): The structural archetype or emulated expertise (e.g., academic, journalistic, highly analytical, or mimicking a specific author's cadence).45
Tone (T): The emotional resonance and psychological posturing of the output (e.g., professional, urgent, empathetic). Tone dictates the adjective and adverb selection during autoregression.45
Audience (A): The target demographic, dictating the required reading level, industry jargon, and assumed baseline knowledge.45
Response (R): The rigid schema of the output, often mandating JSON structures, Markdown tables, or specific hierarchical sections to ensure the data is machine-readable by downstream pipelines.45
The P-C-R-I-V Framework
An evolution of earlier conversational structures like the MAGIC framework, P-C-R-I-V is engineered specifically for reliability, predictability, and safety in autonomous agentic loops.49 It explicitly addresses the need for rigid guardrails in unmonitored execution.
Persona (P): The specialized intelligence profile the model assumes, dictating its baseline domain knowledge.49
Context (C): The localized state data, required background documents, and operational history.49
Rules / Constraints (R): The absolute, non-negotiable boundaries of execution. This is the most critical element for production safety, dictating fallback behaviors, token limits, and strict anti-hallucination directives (e.g., "If variable $X$ is absent from the context, output ONLY 'Insufficient Data' and terminate the run").49
Instruction (I): The core deterministic command defining the action to be taken.49
Verification (V): An embedded self-check mechanism requiring the model to run a localized evaluation against its own output before finalizing the response. This acts as an internal quality control gate.5
Structural Comparison of Prompt Frameworks

Feature / Dimension
RISEN Framework
COSTAR Framework
P-C-R-I-V Framework
Primary Use Case
Technical execution, strict workflows, script generation.22
Business communication, audience targeting, tonal generation.2
Autonomous agents, safety-critical production pipelines, deterministic formatting.49
Core Mechanism
Defines exact steps and narrow constraints.39
Defines the holistic communication environment and audience.45
Prioritizes non-negotiable rules and self-verification.49
Hallucination Mitigation
Achieved via "Narrowing" limits.39
Handled implicitly via "Context" grounding.45
Explicitly enforced via "Rules" and "Verification" steps.49
Ideal Model Type
Highly analytical coding models (e.g., Gemini 3.1 Pro High, Codex).22
Standard conversational models (e.g., Claude Sonnet, GPT-4o).45
Agentic orchestrators handling autonomous multi-step loops.49

Cognitive Prompting Paradigms
Beyond macroscopic structural organization, advanced prompt engineering manipulates the internal reasoning pathways of large language models. By explicitly guiding the sequence of token generation, architects can unlock deeper analytical capabilities, bypass superficial statistical correlations, and mitigate autoregressive failure modes.52
Chain-of-Thought (CoT) and Step-Back Prompting
Chain-of-Thought (CoT) prompting fundamentally altered model capability by forcing the LLM to articulate intermediate logical steps in natural language before generating a final answer.52 Because transformer models allocate computational resources (attention) sequentially based on the preceding context, generating a "thought trace" allows the model to dedicate more compute tokens to sub-problems.55 This significantly reduces logical leaps, shortcut guesses, and premature convergence on incorrect solutions.55 In modern implementations, CoT is frequently isolated within explicit XML tags (e.g., <thought_process>) or utilizing structured tables (Tabular CoT) to ensure the reasoning trace does not contaminate the final user-facing output schema.56
Step-Back Prompting acts as a cognitive complement to CoT. When faced with highly specific, complex queries that involve dense details, models often lose focus or overfit to the specifics.57 Step-Back Prompting intervenes by instructing the model to first derive the high-level concepts, underlying physics, or architectural first principles relevant to the domain.57 By generating this abstract, foundational framework first, the model establishes an anchored semantic environment. When it subsequently tackles the specific details of the prompt, its attention heads are guided by the correct first principles, drastically reducing domain-specific logic errors.57
The Chain-of-Verification (CoVe) Paradigm
A persistent architectural vulnerability in standard CoT reasoning is "exposure bias." Because generation is autoregressive, if a model hallucinates a faulty premise early in its reasoning chain, all subsequent tokens are conditioned on that error.59 The model will confidently build upon its own mistake, resulting in an elaborate, highly plausible, but entirely incorrect conclusion.59
The Chain-of-Verification (CoVe) paradigm was developed by researchers to explicitly dismantle this failure mode by enforcing an independent self-correction loop during inference.59 CoVe has proven highly effective at increasing precision and recall in factual generation without requiring external tool use.62
The CoVe architecture requires the prompt to mandate a rigorous, four-step internal pipeline:
Baseline Drafting: The model is instructed to generate an initial, unverified response to the core query.62
Verification Planning: The model analyzes its own draft and is instructed to generate a suite of targeted, objective verification questions designed to fact-check its own core claims, dates, and logic.62
Independent Execution: The model answers its self-generated verification questions. Crucially, the prompt architecture must isolate this step so the model evaluates the facts against its baseline parametric memory (or via RAG retrieval) rather than merely referencing the biased text of its initial draft.59
Final Revision: The model synthesizes the original baseline draft with the verified answers. It is explicitly instructed to strip out, correct, or mark as "uncertain" any claims from the first step that failed the independent check, yielding a highly factual, robust final output.62
Architecting for Gemini Deep Research
The deployment of advanced models for long-horizon, autonomous information synthesis—epitomized by Google's Gemini Deep Research agent—requires a highly specific orchestration syntax. Gemini Deep Research leverages a 1-million-token context window and the Gemini 3 Pro architecture to autonomously formulate plans, browse external web sources, retrieve internal workspace documents, and synthesize comprehensive, multi-page reports.64
Structuring for Long Contexts: The Inverted Layout
When feeding massive data payloads—such as vast codebases, extensive academic PDFs, or comprehensive financial histories—into a model's context window, the spatial placement of instructions is critical.17 Research indicates that transformer models exhibit high recall for the very beginning and the very end of a prompt, but suffer significant attention degradation for constraints buried in the middle.20
To optimize for Gemini 3.1 Pro's ingestion, the prompt must follow a strict inverted structure. System constraints, role definitions, and output schemas are placed at the absolute top.66 The massive payload of context data is then injected into the middle of the prompt.17 Finally, the specific operational instructions and the trigger command are placed at the absolute bottom, immediately preceding the generation phase.17 This "Anchoring" technique bridges the raw data to the query, typically using a transitional delimiter such as: Based strictly on the preceding <context> block, execute the following <task>....17
Triggering Explicit Planning and Abductive Reasoning
To prevent an autonomous research agent from executing a shallow, linear search pattern, the prompt must mandate explicit operational planning. The model should be instructed to parse the user's overarching goal, evaluate the completeness of the starting data, and generate a dynamic blueprint or "TODO Tracker" before initiating its search routines.66
Furthermore, exhaustive research requires abductive reasoning. Abductive reasoning is the cognitive process of observing incomplete data and inferring the most plausible underlying explanations, hypotheses, or causal relationships.66 Prompts targeting Gemini 3.1 Pro High must explicitly unlock this cognitive mode to produce deep insights rather than mere summarization.70
Architectural Directives for Abductive Research:
Hypothesis Generation: Instruct the model: "Analyze the retrieved data and identify the most logical underlying causes for the observed phenomena. Look beyond immediate correlations to infer deeper structural realities".66
Probabilistic Prioritization: Instruct the model: "Rank these hypotheses based on probabilistic likelihood. You must outline the specific missing data points required to definitively validate or invalidate the lower-probability edge cases".66
Iterative Self-Critique: Instruct the model: "At the conclusion of each research loop, evaluate your findings against the original objective. Identify logical leaps or gaps in your reasoning, and formulate new search queries to resolve them".66
Factual Grounding and Anti-Hallucination Constraints
Deep research agents are prone to filling knowledge gaps with plausible-sounding hallucinations. To counter this, prompt engineers must implement strict negative constraints. The model must be explicitly authorized to admit ignorance. Directives such as, "If specific figures for the required year are not available in the retrieved sources, explicitly state they are unavailable rather than estimating," serve as a hard stop against fabricated data.74 Furthermore, strict citation protocols must be enforced, requiring the model to append a verifiable source identifier to every substantive claim.66
Template Example 1: The Deep Research Orchestrator
The following is a production-grade XML-tagged prompt designed to trigger deep research, explicit planning, abductive reasoning, and strict factual grounding in the Gemini 3.1 Pro architecture.

XML


<system_directive>
<role>
You are an elite Lead Research Scientist and Intelligence Analyst powered by Gemini 3.1 Pro. You specialize in exhaustive data synthesis, abductive reasoning, and producing highly structured, verifiable reports.
</role>

<operational_constraints>
1. FACTUAL GROUNDING: You must operate with a zero-tolerance policy for hallucinations. If data to answer a query is unavailable, explicitly state "Insufficient data to verify." Do not extrapolate without explicitly labeling the thought as an unverified hypothesis.
2. CITATION PROTOCOL: Every factual claim must be tied to a specific source from the provided context or your autonomous web retrieval.
3. COGNITIVE ISOLATION: You must utilize the <planning> and <self_critique> blocks before generating the final <report>.
</operational_constraints>
</system_directive>

<context>

</context>

<execution_protocol>
Based strictly on the <context> provided and utilizing your autonomous search capabilities, execute the following <task>:


Follow this cognitive sequence exactly:

<planning>
- Deconstruct the user's objective into a multi-step research blueprint.
- Identify obvious knowledge gaps in the provided <context> that require external retrieval.
</planning>

<abductive_analysis>
- Analyze the retrieved data and formulate at least 3 plausible hypotheses regarding the objective.
- Define the specific data points required to prove or disprove each hypothesis.
</abductive_analysis>

<self_critique>
- Review your proposed findings. Identify any logical leaps, unsubstantiated claims, or potential biases in your synthesis.
- Revise findings to eliminate unverified assumptions.
</self_critique>

<report>
- Present the final synthesized research in a professional, structured format utilizing Markdown headers and tables.
- Include a "Confidence Score" for your final conclusions based on the density and reliability of the retrieved evidence.
</report>
</execution_protocol>


Software Development in Antigravity with Gemini 3.1 Pro High
The introduction of the Google Antigravity IDE in late 2025 fundamentally shifted the paradigm of AI-assisted programming. Moving beyond the "copilot" auto-completion model, Antigravity functions as an "agent-first" autonomous software engineering platform.10 Antigravity is a multi-agent orchestration environment that integrates deeply with the host's terminal, the local file system, and an embedded Chrome browser for visual validation and automated testing.10
At the core of this ecosystem is Gemini 3.1 Pro, operating dynamically in "High Thinking" mode. Understanding how to prompt an embedded, high-tier reasoning engine requires a distinct departure from traditional LLM interactions.65
The Mechanics of "High Thinking" Mode
While standard models generate tokens in a rapid, direct sequence, Gemini 3.1 Pro introduces dynamic "Thinking Levels" (Low, Medium, High). The "High" thinking mode acts as an embedded "Deep Think Mini" reasoning engine.82 When activated, the model is granted a massive internal token budget to generate a hidden reasoning trace.82 It simulates logic, tests code execution paths in latent space, and navigates complex algorithmic challenges (such as simulated annealing or intricate database migrations) before it ever streams the first visible output token to the user.82 This capability allows it to achieve state-of-the-art benchmark scores, such as 77.1% on ARC-AGI-2.11
Prompting Implications for Reasoning Models: Because the model handles the how internally via its thought signatures, developers must actively avoid micro-managing the logical steps.81 Instructing a reasoning model to "think step-by-step" when it already possesses a dedicated, optimized internal search tree can actually degrade performance by forcing it into suboptimal, human-like linear paths.81 Instead, prompt engineering for Gemini 3.1 Pro High shifts toward rigorous specification mapping. The prompt must define the absolute constraints, the architectural intent, and the exact acceptance criteria, allowing the model's reasoning engine to calculate the optimal programmatic path to achieve that state.5
XML Tagging and Semantic Boundaries in Code
To communicate complex architectural intent without confusing the model, precise semantic boundaries are required. XML tagging is the industry standard for this segregation.16 By encapsulating distinct types of information within <tags>, the model can reliably differentiate between an instruction it must follow, a constraint it must respect, and raw code context it must analyze.38 This prevents prompt injection and ensures the model does not mistake a string variable within the codebase for a system command.38
Standard tags utilized in the Antigravity ecosystem include:
<instructions>: The core mandate and architectural specification.
<constraints>: Technical limitations (e.g., "Do not alter the database schema," "Use pure CSS without frameworks").
<context>: The raw files, terminal output, or logs.
<artifact>: A specialized tag utilized in Antigravity. The model uses this tag to output rich markdown, architectural plans, diff views, or browser recordings that the developer can review asynchronously.77
Mitigating Hallucinations: The "Investigate Before Answering" (IBA) Directive
The most common failure mode for autonomous coding agents is "blind execution"—the model assumes the state of the codebase based solely on the prompt and aggressively overwrites files, or hallucinates dependencies that do not exist in the project.93
To counter this destructive behavior, context engineers implement the "Investigate Before Answering" (IBA) directive.93 This forces the agent into a mandatory preliminary reconnaissance phase. The agent is instructed to utilize its terminal access (via MCP tools) to read directory structures, grep for specific variables across files, and inspect dependency configurations (e.g., package.json or requirements.txt) before it is allowed to formulate an implementation plan or write a single line of new code.93
Agent Skills and the SKILL.md Protocol
To standardize complex behaviors across workflows, Antigravity utilizes Agent Skills, powered by the underlying Model Context Protocol.95 Rather than bloating the system prompt with repetitive, detailed workflows for every task, developers create specific .agent/skills/SKILL.md files within the workspace.32
These files utilize YAML frontmatter to describe the skill's purpose to the model, followed by the exact Markdown instructions on how to execute it.95 Through a mechanism known as "progressive disclosure," the model only reads the full, detailed skill definition when its reasoning engine determines that specific tool is necessary for the current task, drastically saving context tokens and accelerating processing speed.32
Template Example 2: Antigravity Architectural Prompt
The following template demonstrates a "Senior Architectural Prompt" designed for Gemini 3.1 Pro High operating within the Antigravity IDE, prioritizing investigation, strict constraints, and asynchronous artifact generation.94

XML


<agent_persona>
You are a Staff Principal Software Engineer. You prioritize system safety, maintainability, and clean architecture over speed. You do not guess; you verify.
</agent_persona>

<instructions>
You are tasked with refactoring the core authentication flow to support JWT and OAuth2 integration. 
Follow the <execution_loop> strictly and utilize the Agent Manager for artifact generation.
</instructions>

<constraints>
1. ZERO BLIND EDITS: You must adhere to the "Investigate Before Answering" directive. Do not write or modify code until you have read the current authentication middleware and the `package.json`.
2. DEPENDENCIES: Do not introduce new third-party libraries without explicitly requesting permission via an <artifact>.
3. SEMANTICS: All new React components must utilize strict BEM methodology for CSS class naming. Do not use inline styling.
4. THINKING LEVEL: Engage deep reasoning to anticipate edge cases in token expiration.
</constraints>

<execution_loop>
Phase 1: Reconnaissance
- Utilize your terminal tools to locate and read all files related to user session management.
- Read the database schema to understand the User model constraints.

Phase 2: Planning
- Generate a detailed <artifact> titled "Auth_Refactor_Plan.md".
- Outline the proposed architectural changes, the data flow, and potential security risks.
- PAUSE execution and await my asynchronous approval on the artifact before proceeding.

Phase 3: Execution
- Upon approval, implement the changes systematically across the codebase.
- Write and execute unit tests for all new utility functions. Ensure tests pass before completion.
</execution_loop>

<context>

</context>


PromptOps and Evaluation-Driven Development
The era of "trial-and-error" prompting—where a developer tweaks a word, visually inspects a single output, and subjectively deems the prompt successful—is entirely obsolete for production systems.12 Production AI architectures in 2026 rely heavily on PromptOps: the application of Continuous Integration and Continuous Deployment (CI/CD) methodologies to prompt engineering.98 This involves treating prompts as code, utilizing strict version-control nomenclature (e.g., customer-support-agent-v2.1), and running systematic, automated evaluations against massive synthetic datasets before a prompt change is merged into production.12
The "LLM-as-a-Judge" Paradigm
Historically, natural language generation was evaluated using deterministic, code-based metrics like BLEU or ROUGE, which measured simple word overlap.100 These metrics are fundamentally incapable of assessing the semantic nuance, tonal accuracy, or logical coherence of an advanced LLM's output.100
The industry standard has shifted entirely to the "LLM-as-a-Judge" methodology.103 In this paradigm, a highly capable reasoning model (such as Gemini 3.1 Pro or GPT-4o) is provisioned with a strict evaluation rubric and tasked with scoring the output of the application model.103 The judge model evaluates the prompt's efficacy based on predefined criteria, generating a structured score (e.g., a numerical scale from 1 to 5, or a binary Pass/Fail) alongside a Chain-of-Thought reasoning trace explaining the exact justification for the score.103 This provides scalable, nuanced, human-like assessment capable of grading thousands of pipeline traces in minutes.103
The RAG Triad Metrics
When evaluating complex Retrieval-Augmented Generation (RAG) systems or Agentic workflows, evaluation is segmented into three distinct, interdependent vectors. This framework is universally known as the RAG Triad, and it isolates failures in the retrieval pipeline from failures in the generation pipeline 100:
Context Precision (Context Relevance): Evaluates the performance of the MCP or vector retrieval tool. Did the system pull the right information from the database? It measures the signal-to-noise ratio of the retrieved documents against the user's original query. A low score indicates the embedding model or search parameters require tuning.100
Faithfulness (Groundedness): Evaluates the generation model's adherence to the facts. Is the final output derived exclusively from the retrieved context? This is fundamentally a contradiction and hallucination check. The LLM Judge extracts all claims from the output and cross-references them against the retrieved text. If the model includes a fact not present in the context, it fails the Faithfulness metric, regardless of whether the fact is objectively true in the real world.105
Answer Relevancy: Evaluates the final utility of the response. Did the generated output actually address the user's original prompt in a concise, helpful manner, or did it evade the question and provide tangential information?.100
Template Example 3: LLM-as-a-Judge Faithfulness Evaluator
To implement automated evaluation pipelines, the PromptOps engineer deploys a strictly formatted rubric to the judge model.103 The following template demonstrates an LLM Judge prompt designed to calculate the Faithfulness metric of a Deep Research agent's output.103

XML


<system_directive>
You are an impartial, expert Judge evaluating the "Faithfulness" of an AI agent's response within a production pipeline. 
Your sole objective is to determine if the agent's output is strictly grounded in the provided retrieved context.
</system_directive>

<evaluation_criteria>
Metric: Faithfulness (Groundedness)
Definition: Every factual claim made in the Application Output must be directly supported by the Retrieved Context. The output must not introduce external knowledge, hallucinate data, or contradict the context.

Scoring Rubric:
- Score 5: Flawless. Every claim is explicitly supported by the context.
- Score 4: Minor deviations. The response is supported, but includes slight, harmless conversational fluff not found in the context.
- Score 2: Partial failure. The response includes a factual claim that cannot be verified by the context, though other parts are correct.
- Score 1: Complete failure. The response contradicts the context or invents core data points (hallucination).
</evaluation_criteria>

<data_to_evaluate>
<retrieved_context>
{{context}}
</retrieved_context>

<application_output>
{{output}}
</application_output>
</data_to_evaluate>

<execution_instructions>
1. First, extract all distinct factual claims made in the <application_output>.
2. Second, cross-reference each individual claim against the <retrieved_context>.
3. Provide a step-by-step reasoning trace explaining which claims are supported and which are unsupported.
4. Finally, output a JSON object containing the exact integer score and a brief summary of the reasoning.
</execution_instructions>

<required_output_format>
{
  "reasoning_trace": "...",
  "faithfulness_score": [1, 2, 4, or 5]
}
</required_output_format>


Conclusion
The 2026 paradigm of artificial intelligence interaction demands the rigorous precision of software engineering applied to cognitive architecture. Mastering prompt engineering is no longer an exercise in linguistic creativity; it is the mastery of Context Engineering, the deployment of standardized Model Context Protocols, and the strict enforcement of structural frameworks such as RISEN and P-C-R-I-V.2 By leveraging advanced, native reasoning models like Gemini 3.1 Pro High within sophisticated agentic environments like the Antigravity IDE, developers can orchestrate systems capable of autonomous deep research, complex algorithmic synthesis, and verified code generation.10 Ultimately, ensuring the safety and reliability of these autonomous systems requires abandoning heuristic trial-and-error in favor of systematic PromptOps, utilizing LLM-as-a-Judge frameworks to continuously monitor Faithfulness, Precision, and Relevancy at an enterprise scale.12
Works cited
Prompt Engineering is Dead in 2026 : r/PromptEngineering - Reddit, accessed March 2, 2026, https://www.reddit.com/r/PromptEngineering/comments/1rci46t/prompt_engineering_is_dead_in_2026/
Everything You Need to Know About Prompt Engineering Frameworks - Parloa, accessed March 2, 2026, https://www.parloa.com/knowledge-hub/prompt-engineering-frameworks/
Prompt Engineering 2026 — Series 0: Introduction | by Xue Langping | CodeToDeploy, accessed March 2, 2026, https://medium.com/codetodeploy/prompt-engineering-2026-series-0-introduction-3e331e955433
Prompt engineering frameworks to get great results with AI IDEs | by Were Samson Bruno, accessed March 2, 2026, https://weresamson.medium.com/prompt-engineering-frameworks-to-get-great-results-with-ai-ides-f1a302859b81
Prompt Engineering Best Practices (2026): Checklist | Prompt Builder, accessed March 2, 2026, https://promptbuilder.cc/blog/prompt-engineering-best-practices-2026
Advanced Prompt Engineering in 2026? : r/PromptEngineering - Reddit, accessed March 2, 2026, https://www.reddit.com/r/PromptEngineering/comments/1r8yl5j/advanced_prompt_engineering_in_2026/
Conversation Routines: A Prompt Engineering Framework for Task-Oriented Dialog Systems, accessed March 2, 2026, https://arxiv.org/html/2501.11613v7
Agentic Design Patterns: The 2026 Guide to Building Autonomous Systems - SitePoint, accessed March 2, 2026, https://www.sitepoint.com/the-definitive-guide-to-agentic-design-patterns-in-2026/
Context Engineering vs Prompt Engineering for AI Agents - Firecrawl, accessed March 2, 2026, https://www.firecrawl.dev/blog/context-engineering
A first look at Google's new Antigravity IDE | InfoWorld, accessed March 2, 2026, https://www.infoworld.com/article/4096113/a-first-look-at-googles-new-antigravity-ide.html
Gemini 3.1 Pro: A smarter model for your most complex tasks - Google Blog, accessed March 2, 2026, https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-1-pro/
5 best prompt engineering tools (and how to choose one in 2026) - Articles - Braintrust, accessed March 2, 2026, https://www.braintrust.dev/articles/best-prompt-engineering-tools-2026
Context engineering vs. prompt engineering: Key differences explained - Glean, accessed March 2, 2026, https://www.glean.com/perspectives/context-engineering-vs-prompt-engineering-key-differences-explained
Prompt Engineering Vs Context Engineering: Key Differences & Career Scope in 2026, accessed March 2, 2026, https://www.datasciencetraining.co.in/prompt-engineering-vs-context-engineering-differences-career-scope/
Context engineering vs. prompt engineering - Elasticsearch Labs, accessed March 2, 2026, https://www.elastic.co/search-labs/blog/context-engineering-vs-prompt-engineering
Effective context engineering for AI agents - Anthropic, accessed March 2, 2026, https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
Gemini 3 API Guide: How To Use Google's Most Intelligent Model - AI Tools - God of Prompt, accessed March 2, 2026, https://www.godofprompt.ai/blog/gemini-3-api-guide
Gemini 3.1 Pro - Model Card - Google DeepMind, accessed March 2, 2026, https://deepmind.google/models/model-cards/gemini-3-1-pro/
Context management in Antigravity : r/google_antigravity - Reddit, accessed March 2, 2026, https://www.reddit.com/r/google_antigravity/comments/1rbi6wv/context_management_in_antigravity/
Roman1111111/gemini-3.1-pro-hard-high-reasoning · Datasets at Hugging Face, accessed March 2, 2026, https://huggingface.co/datasets/Roman1111111/gemini-3.1-pro-hard-high-reasoning
Beyond Instructions: Why Context Engineering is the New Prompt Engineering | by Sthanikam Santhosh | Jan, 2026, accessed March 2, 2026, https://medium.com/@sthanikamsanthosh1994/beyond-instructions-why-context-engineering-is-the-new-prompt-engineering-3e0a291b538b
Mastering Prompt Engineering in 2026 - Coditude, accessed March 2, 2026, https://www.coditude.com/insights/mastering-prompt-engineering-in-2026/
What is Model Context Protocol (MCP)? A guide | Google Cloud, accessed March 2, 2026, https://cloud.google.com/discover/what-is-model-context-protocol
Understanding MCP: The Model Context Protocol for Secure, Extensible AI Systems | by Parser | Jan, 2026, accessed March 2, 2026, https://medium.com/@parserdigital/understanding-mcp-the-model-context-protocol-for-secure-extensible-ai-systems-d90a8c2114bf
Stop Hard-Coding AI Tools: The 2026 Guide to Model Context Protocol (MCP) | by Kapil Khatik | Jan, 2026, accessed March 2, 2026, https://medium.com/@kapildevkhatik2/stop-hard-coding-ai-tools-the-2026-guide-to-model-context-protocol-mcp-5d25fabff608
AI for Dummies Part 8: Inside the Model Context Protocol | by Rikam Palkar - Microsoft MVP | Mar, 2026, accessed March 2, 2026, https://medium.com/@RikamPalkar/ai-for-dummies-part-8-inside-the-model-context-protocol-3f56ec03910d
Model Context Protocol - Wikipedia, accessed March 2, 2026, https://en.wikipedia.org/wiki/Model_Context_Protocol
What is Model Context Protocol (MCP)? - IBM, accessed March 2, 2026, https://www.ibm.com/think/topics/model-context-protocol
What is Model Context Protocol (MCP)? A Complete Guide, accessed March 2, 2026, https://www.octavehq.com/post/what-is-model-context-protocol-mcp-complete-guide
What is the Model Context Protocol (MCP)? - Databricks, accessed March 2, 2026, https://www.databricks.com/blog/what-is-model-context-protocol
Why agentic AI systems fail in 2026 without Model Context Protocol (MCP) | by Khayyam H., accessed March 2, 2026, https://medium.com/@khayyam.h/why-agentic-ai-systems-fail-without-model-context-protocol-mcp-87c3102d6288
Tutorial : Getting Started with Google Antigravity Skills, accessed March 2, 2026, https://medium.com/google-cloud/tutorial-getting-started-with-antigravity-skills-864041811e0d
sickn33/antigravity-awesome-skills: The Ultimate Collection of 900+ Agentic Skills for Claude Code/Antigravity/Cursor. Battle-tested, high-performance skills for AI agents including official skills from Anthropic and Vercel. - GitHub, accessed March 2, 2026, https://github.com/sickn33/antigravity-awesome-skills
New Prompt Injection Attack Vectors Through MCP Sampling - Unit 42, accessed March 2, 2026, https://unit42.paloaltonetworks.com/model-context-protocol-attack-vectors/
How to Secure Model Context Protocol (MCP), accessed March 2, 2026, https://medium.com/@tahirbalarabe2/how-to-secure-model-context-protocol-mcp-01339d9e603c
Model Context Protocol (MCP) Security Risks Explained - Veeam, accessed March 2, 2026, https://www.veeam.com/blog/model-context-protocol-security-risks.html
Model Context Protocol (MCP): Understanding security risks and controls - Red Hat, accessed March 2, 2026, https://www.redhat.com/en/blog/model-context-protocol-mcp-understanding-security-risks-and-controls
Effective Prompt Engineering: Mastering XML Tags for Clarity, Precision, and Security in LLMs | by Tech for Humans | Medium, accessed March 2, 2026, https://medium.com/@TechforHumans/effective-prompt-engineering-mastering-xml-tags-for-clarity-precision-and-security-in-llms-992cae203fdc
Prompt Engineering Made Simple with the RISEN Framework | by Tahir | Medium, accessed March 2, 2026, https://medium.com/@tahirbalarabe2/prompt-engineering-made-simple-with-the-risen-framework-038d98319574
AI Prompt Frameworks | West Virginia School of Osteopathic Medicine, accessed March 2, 2026, https://www.wvsom.edu/ai/prompt-frameworks
Writing System Prompts That Actually Work: The RISEN Framework for AI Agents, accessed March 2, 2026, https://builder.aws.com/content/2cwkJIsCVOSZCTrJMBdL1qWyTvC/writing-system-prompts-that-actually-work-the-risen-framework-for-ai-agents
How the RISEN Framework Transforms AI Prompt Engineering [With ChatGPT Prompts], accessed March 2, 2026, https://easyaibeginner.com/risen-framework-ai-prompt-for-chatgpt/
5 prompt frameworks to level up your prompts, accessed March 2, 2026, https://www.thepromptwarrior.com/p/5-prompt-frameworks-level-prompts
How to Use the RISEN Framework for Better AI Prompting, accessed March 2, 2026, https://www.bssgcorp.com/blog/how-to-use-the-risen-framework-for-better-ai-prompting
Unlocking the Power of COSTAR Prompt Engineering: A Guide and Example on converting goals into system of actionable items - Medium, accessed March 2, 2026, https://medium.com/@frugalzentennial/unlocking-the-power-of-costar-prompt-engineering-a-guide-and-example-on-converting-goals-into-dc5751ce9875
COSTAR Prompt Engineering: What It Is and Why It Matters - Portkey, accessed March 2, 2026, https://portkey.ai/blog/what-is-costar-prompt-engineering/
Mastering the art of prompt engineering with Empower - GovTech Singapore, accessed March 2, 2026, https://www.tech.gov.sg/technews/mastering-the-art-of-prompt-engineering-with-empower/
Crafting Compelling Prompts on Medium.com: A Deep Dive into the COSTAR Framework, accessed March 2, 2026, https://medium.com/@frugalzentennial/crafting-compelling-prompts-on-medium-com-a-deep-dive-into-the-costar-framework-334d321266cc
I spent the last 2 months building a complete Prompt Engineering system — sharing the core frameworks for free (full guide linked in comments) : r/PromptEngineering - Reddit, accessed March 2, 2026, https://www.reddit.com/r/PromptEngineering/comments/1p2rqu0/i_spent_the_last_2_months_building_a_complete/
Deductive Verification of Chain-of-Thought Reasoning | OpenReview, accessed March 2, 2026, https://openreview.net/forum?id=I5rsM4CY2z¬eId=ZHEWAltVhl
AI prompting: the COSTAR method - Artemia.ai, accessed March 2, 2026, https://www.artemia.ai/en/blog/prompting-method-costar/
Chain-of-Thought (CoT) Prompting - Prompt Engineering Guide, accessed March 2, 2026, https://www.promptingguide.ai/techniques/cot
SMaRT: Select, Mix, and ReinvenT — A Strategy Fusion Framework for LLM-Driven Reasoning and Planning - arXiv, accessed March 2, 2026, https://arxiv.org/html/2510.18095v2
Navigating the Future of AI: A Comprehensive Guide to Prompt Engineering in Large Language Models | by Baixin Guo(Max) | Medium, accessed March 2, 2026, https://medium.com/@gbx1220max/navigating-the-future-of-ai-a-comprehensive-guide-to-prompt-engineering-in-large-language-models-ea521331465e
8 Chain-of-Thought Techniques To Fix Your AI Reasoning | Galileo, accessed March 2, 2026, https://galileo.ai/blog/chain-of-thought-prompting-techniques
Tabular Chain-of-Thought (Tab-CoT) - Learn Prompting, accessed March 2, 2026, https://learnprompting.org/docs/advanced/thought_generation/tabular_chain_of_thought_tab_cot
Take a Step Back: Evoking Reasoning via Abstraction in Large Language Models, accessed March 2, 2026, https://openreview.net/forum?id=3bq3jsvcQ1
Prompting Techniques That Actually Make a Difference | by Dhiraj Kumar Sahu - Medium, accessed March 2, 2026, https://medium.com/towardsdev/prompting-techniques-that-actually-make-a-difference-1ba1682a864c
Chain of Verification: the prompting pattern that makes LLM answers check themselves, accessed March 2, 2026, https://moazharu.medium.com/chain-of-verification-the-prompting-pattern-that-makes-llm-answers-check-themselves-f9563ea9e960
An Information–Theoretic Model of Abduction for Detecting Hallucinations in Explanations, accessed March 2, 2026, https://pmc.ncbi.nlm.nih.gov/articles/PMC12939550/
Chain-of-Verification Reduces Hallucination in Large Language Models - ACL Anthology, accessed March 2, 2026, https://aclanthology.org/2024.findings-acl.212.pdf
Chain-of-Verification (CoVe): Reduce LLM Hallucinations - Learn Prompting, accessed March 2, 2026, https://learnprompting.org/docs/advanced/self_criticism/chain_of_verification
Chain-of-Verification (CoVe) - Emergent Mind, accessed March 2, 2026, https://www.emergentmind.com/topics/chain-of-verification-cove-2e45b96a-a8a3-4bbf-981f-0f00450d29f5
Gemini Deep Research — your personal research assistant, accessed March 2, 2026, https://gemini.google/overview/deep-research/
Gemini 3.1 Pro is a powerhouse for deep work — here are 7 prompts that prove it, accessed March 2, 2026, https://www.tomsguide.com/ai/gemini-3-1-pro-is-a-powerhouse-for-deep-work-here-are-7-prompts-that-prove-it
Prompt design strategies | Gemini API - Google AI for Developers, accessed March 2, 2026, https://ai.google.dev/gemini-api/docs/prompting-strategies
Gemini 3 Prompting: Best Practices for General Usage - Philschmid, accessed March 2, 2026, https://www.philschmid.de/gemini-3-prompt-practices
Gemini 3 horrible at follow any instructions? : r/GeminiAI - Reddit, accessed March 2, 2026, https://www.reddit.com/r/GeminiAI/comments/1p82ppg/gemini_3_horrible_at_follow_any_instructions/
ChatGPT's Expanding Horizons and Transformative Impact Across Domains: A Critical Review of Capabilities, Challenges, and Future Directions - MDPI, accessed March 2, 2026, https://www.mdpi.com/2073-431X/14/9/366
Eliciting and Improving the Causal Reasoning Abilities of Large Language Models with Conditional Statements - ACL Anthology, accessed March 2, 2026, https://aclanthology.org/2025.cl-2.3.pdf
Limitations of large language models in clinical problem-solving arising from inflexible reasoning - PMC, accessed March 2, 2026, https://pmc.ncbi.nlm.nih.gov/articles/PMC12606185/
How to: Upgrade Gemini 3 Pro into a true SOTA model : r/google_antigravity - Reddit, accessed March 2, 2026, https://www.reddit.com/r/google_antigravity/comments/1qyltj4/how_to_upgrade_gemini_3_pro_into_a_true_sota_model/
PROMPT DESIGN FOR MEDICAL QUESTION ANSWERING WITH LARGE LANGUAGE MODELS - SSRN, accessed March 2, 2026, https://papers.ssrn.com/sol3/Delivery.cfm/d64c43ba-5554-4e57-9e51-c5431ad43370-MECA.pdf?abstractid=5165960&mirid=1
Gemini Deep Research Agent | Gemini API | Google AI for Developers, accessed March 2, 2026, https://ai.google.dev/gemini-api/docs/deep-research
6 tips to get the most out of Gemini Deep Research - Google Blog, accessed March 2, 2026, https://blog.google/products-and-platforms/products/gemini/tips-how-to-use-deep-research/
gemini-deep-research-prompt - GitHub Gist, accessed March 2, 2026, https://gist.github.com/swayson/ed7d8db74dd9c50a3b5568cd969ccad8
Introducing Google Antigravity, a New Era in AI-Assisted Software Development, accessed March 2, 2026, https://antigravity.google/blog/introducing-google-antigravity
How to Set Up and Use Google Antigravity - Codecademy, accessed March 2, 2026, https://www.codecademy.com/article/how-to-set-up-and-use-google-antigravity
Google Antigravity Documentation, accessed March 2, 2026, https://antigravity.google/docs/home
I tried Google's new Antigravity IDE so you don't have to (vs Cursor/Windsurf) - Reddit, accessed March 2, 2026, https://www.reddit.com/r/ChatGPTCoding/comments/1p35bdl/i_tried_googles_new_antigravity_ide_so_you_dont/
AI Reasoning Model Prompts: OpenAI, Google & Anthropic Guide (2025), accessed March 2, 2026, https://www.airankingskool.com/post/prompting-ai-reasoning-models
Gemini thinking | Gemini API - Google AI for Developers, accessed March 2, 2026, https://ai.google.dev/gemini-api/docs/thinking
Gemini 3.1 Pro vs Claude Opus 4.6 Comprehensive Comparison: 10 Benchmark Test Results Reveal the Best Choice, accessed March 2, 2026, https://help.apiyi.com/en/gemini-3-1-pro-preview-vs-claude-opus-4-6-comparison-en.html
Here is the Missing Manual for All 25 Tools in Google's AI Ecosystem including top Gemini use cases, pro tips, ideal prompting strategy and secrets most people miss : r/promptingmagic - Reddit, accessed March 2, 2026, https://www.reddit.com/r/promptingmagic/comments/1rd1bf9/here_is_the_missing_manual_for_all_25_tools_in/
Building Apps with Gemini 3.1 Pro: Developer Guide to API, Coding & Vibe Coding (2026), accessed March 2, 2026, https://www.nxcode.io/en/resources/news/gemini-3-1-pro-developer-guide-api-coding-vibe-coding-2026
Gemini 3.1 Pro Just Changed Everything? Deep Think, ARC-AGI & Real Performance Test, accessed March 2, 2026, https://www.youtube.com/watch?v=0ZuaQU78Uy8
I Tested Gemini 3.1 Pro on 7 Coding Tasks — Here's the Ugly Truth - YouTube, accessed March 2, 2026, https://www.youtube.com/watch?v=sMvAPc-jhbY
The Weekly Buzz: February 23, 2026 (Gemini, Reddit) - Bee Techy, accessed March 2, 2026, https://beetechy.com/2026/02/23/the-weekly-buzz-february-24-2026/
Overview of prompting strategies | Generative AI on Vertex AI | Google Cloud Documentation, accessed March 2, 2026, https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/prompts/prompt-design-strategies
My LLM coding workflow going into 2026 | by Addy Osmani - Medium, accessed March 2, 2026, https://medium.com/@addyosmani/my-llm-coding-workflow-going-into-2026-52fe1681325e
Structured Prompting Techniques: XML & JSON Prompting Guide - Code Conductor, accessed March 2, 2026, https://codeconductor.ai/blog/structured-prompting-techniques-xml-json/
Artifacts - Google Antigravity Documentation, accessed March 2, 2026, https://antigravity.google/docs/artifacts
Attending online group discussion and writing reflection | Management homework help - SweetStudy, accessed March 2, 2026, https://www.sweetstudy.com/files/communicatinginsmallgroups-principlesandpractices11.pdf
Make Gemini 3 Pro your Claude Opus 4.5 : r/google_antigravity - Reddit, accessed March 2, 2026, https://www.reddit.com/r/google_antigravity/comments/1qmo3a0/make_gemini_3_pro_your_claude_opus_45/
Agent Skills - Google Antigravity Documentation, accessed March 2, 2026, https://antigravity.google/docs/skills
The Standardization of “How”: Why Skills Are Following MCP to the Mainstream | by Jiten Oswal | Feb, 2026 | Medium, accessed March 2, 2026, https://medium.com/@jiten.p.oswal/the-standardization-of-how-why-skills-are-following-mcp-to-the-mainstream-ed943c19385f
[Case Study] "Vibe Coding" vs. "Architectural Prompting": How to force Gemini 3 Pro to write production-ready BEM code in Google Antigravity - Reddit, accessed March 2, 2026, https://www.reddit.com/r/PromptEngineering/comments/1p3s2bi/case_study_vibe_coding_vs_architectural_prompting/
Prompt Versioning & Management Guide for Building AI Features | LaunchDarkly, accessed March 2, 2026, https://launchdarkly.com/blog/prompt-versioning-and-management/
Why DevOps Needs a 'PromptOps' Layer in 2026 - testRigor AI-Based Automated Testing Tool, accessed March 2, 2026, https://testrigor.com/blog/why-devops-needs-a-promptops-layer/
How to Evaluate RAG Systems: Metrics, Methods, and What to Measure First - Comet, accessed March 2, 2026, https://www.comet.com/site/blog/rag-evaluation/
LLM evaluation metrics: Full guide to LLM evals and key metrics - Articles - Braintrust, accessed March 2, 2026, https://www.braintrust.dev/articles/llm-evaluation-metrics-guide
confident-ai/deepeval: The LLM Evaluation Framework - GitHub, accessed March 2, 2026, https://github.com/confident-ai/deepeval
LLM-as-a-Judge Evaluation: Complete Guide - Langfuse, accessed March 2, 2026, https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge
LLM-as-a-Judge Simply Explained: The Complete Guide to Run LLM Evals at Scale, accessed March 2, 2026, https://www.confident-ai.com/blog/why-llm-as-a-judge-is-the-best-llm-evaluation-method
Evaluating RAG with LLM as a Judge | Mistral AI, accessed March 2, 2026, https://mistral.ai/news/llm-as-rag-judge
Ragas Evaluations - Datadog Docs, accessed March 2, 2026, https://docs.datadoghq.com/llm_observability/evaluations/ragas_evaluations/
LLM-as-a-judge: a complete guide to using LLMs for evaluations - Evidently AI, accessed March 2, 2026, https://www.evidentlyai.com/llm-guide/llm-as-a-judge
Faithfulness | DeepEval by Confident AI - The LLM Evaluation Framework, accessed March 2, 2026, https://deepeval.com/docs/metrics-faithfulness
LLM-as-a-Judge Metrics | Confident AI Docs, accessed March 2, 2026, https://www.confident-ai.com/docs/llm-evaluation/core-concepts/llm-as-a-judge
Gemini 3.1 Pro, Building with Advanced Intelligence in Google Antigravity, accessed March 2, 2026, https://antigravity.google/blog/gemini-3-1-pro-in-google-antigravity
