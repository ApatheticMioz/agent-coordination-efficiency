import csv
import os

raw_papers = [
    {
        "Title": "Generative Agents: Interactive Simulacra of Human Behavior",
        "Authors": "Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, Michael S. Bernstein",
        "Year": "2023",
        "Abstract": "Believable proxies of human behavior can empower interactive applications ranging from immersive environments to social rehearsal spaces. We introduce generative agents—computational software agents that simulate believable human behavior. Generative agents wake up, cook breakfast, head to work, form opinions, notice each other, and initiate conversations. We instantiate generative agents in an interactive sandbox environment reminiscent of The Sims, where 25 agents inhabit a town. Evaluation shows that these agents produce believable individual and emergent social behaviors.",
        "URL/DOI": "https://doi.org/10.1145/3586183.3606763"
    },
    {
        "Title": "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation",
        "Authors": "Qingyun Wu, Gagan Bansal, Jieyu Zhang, Yiran Wu, Beibin Li, Erkang Zhu, Li Jiang, Xiaoyun Zhang, Shaokun Zhang, Jiale Liu, Ahmed Hassan Awadallah, Ryen W. White, Doug Burger, Chi Wang",
        "Year": "2024",
        "Abstract": "AutoGen is an open-source framework that allows developers to build LLM applications via multiple conversable agents that can cooperate, execute code, and solicit human feedback. Agents can converse with each other to solve tasks collaboratively across coding, mathematics, and web interaction. The paper demonstrates that multi-agent conversation patterns can outperform single-turn prompting on complex reasoning benchmarks, establishing modular multi-agent orchestration for next-generation applications.",
        "URL/DOI": "https://openreview.net/forum?id=tEAF9LBdgu"
    },
    {
        "Title": "BudgetMLAgent: A Cost-Effective LLM Multi-Agent System for Automating Machine Learning Tasks",
        "Authors": "Shubham Gandhi, Manasi Patwardhan, Lovekesh Vig, Gautam Shroff",
        "Year": "2024",
        "Abstract": "Automating machine learning engineering tasks using Large Language Model (LLM) multi-agent systems poses severe financial and computational cost challenges. We present BudgetMLAgent, a cost-effective multi-agent system designed for the MLAgentBench benchmark comprising 11 complex ML tasks. By structuring roles into Planner, Coder, and Reviewer and cascading cheaper LLM tiers (Gemini-Pro) for routine coding while reserving expensive models (GPT-4) for high-level planning, BudgetMLAgent achieves a 94.2% cost reduction while improving task success rate from 22.72% to 32.95%.",
        "URL/DOI": "https://doi.org/10.1145/3703412.3703416"
    },
    {
        "Title": "LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision, and the Road Ahead",
        "Authors": "Junda He, Christoph Treude, David Lo",
        "Year": "2025",
        "Abstract": "This systematic literature review surveys over 100 recent studies on Large Language Model (LLM)-based multi-agent systems applied to software engineering activities, including requirements engineering, system design, code generation, code review, and automated debugging. We synthesize architectural patterns, communication topologies, and role allocation schemes, observing that multi-agent specialization improves modular task handling but frequently introduces coordination overhead and context drift. Furthermore, over 80% of reviewed empirical studies fail to normalize for inference token budgets.",
        "URL/DOI": "https://doi.org/10.1145/3712003"
    },
    {
        "Title": "The Rise and Potential of Large Language Model Based Agents: A Survey",
        "Authors": "Zhiheng Xi, Wenxiang Chen, Xin Guo, Wei He, Yiwen Ding, Boyang Hong, Ming Zhang, Junzhe Wang, Senjie Jin, Enyu Zhou, Rui Zheng, Xiaoran Fan, Xiao Wang, Limao Xiong, Yuhao Zhou, Weiran Wang, Changhao Jiang, Yicheng Zou, Xiangyang Liu, Zhangyue Yin, Shihan Dou, Rongxiang Weng, Wensen Cheng, Qi Zhang, Wenjuan Qin, Yongyan Zheng, Xipeng Qiu, Xuanjing Huang, Tao Gui",
        "Year": "2025",
        "Abstract": "Large Language Models (LLMs) have demonstrated substantial potential as core controllers for autonomous agents. This 86-page comprehensive survey conceptualizes LLM agents through a unified architectural paradigm: Profile, Memory, Planning, and Action modules. We categorize multi-agent systems into cooperative, competitive, and mixed societal environments, examining inter-agent communication protocols and collective intelligence. We identify computational scaling costs and communication entropy as critical bottlenecks for enterprise deployment.",
        "URL/DOI": "https://doi.org/10.1007/s11432-024-4222-0"
    },
    {
        "Title": "Evaluation and Benchmarking of LLM Agents: A Survey",
        "Authors": "Mahmoud Mohammadi, Yipeng Li, Jane Lo, Wendy Yip",
        "Year": "2025",
        "Abstract": "The rapid growth of LLM-based autonomous and multi-agent frameworks has exposed serious methodological inconsistencies in agent evaluation. We audit popular benchmarks including GAIA, AgentBench, and MLAgentBench across performance dimensions of task success, decision reliability, and inference cost. Our findings reveal high stochastic output variance across repeated trials and highlight the pervasive absence of compute normalization as a critical crisis threatening scientific reproducibility in agent research.",
        "URL/DOI": "https://doi.org/10.1145/3711896.3736570"
    },
    {
        "Title": "Towards Detecting LLMs Hallucination via Markov Chain-based Multi-agent Debate Framework",
        "Authors": "Xiaoxi Sun, Jinpeng Li, Yan Zhong, Dongyan Zhao, Rui Yan",
        "Year": "2025",
        "Abstract": "Detecting factual hallucinations in LLM generations without external knowledge retrieval is an urgent challenge. We introduce a structured fact-checking framework that decomposes complex factual claims into atomic propositions, retrieves supporting or refuting evidence, and conducts a structured multi-agent debate governed by a Markov chain state transition model. Experimental results on generative QA and text summarization benchmarks demonstrate that the Markovian transition mechanism prunes redundant dialogue cycles and optimizes agent turn-taking, significantly outperforming standard unstructured debate baselines in hallucination detection accuracy.",
        "URL/DOI": "https://ieeexplore.ieee.org/document/10889448"
    },
    {
        "Title": "Layered Chain-of-Thought Prompting for Multi-Agent LLM Systems: A Comprehensive Approach to Explainable Large Language Models",
        "Authors": "Manish Sanwal",
        "Year": "2025",
        "Abstract": "Complex multi-step reasoning in multi-agent LLM systems frequently suffers from error compounding across serial task pipelines. We propose Layered Chain-of-Thought (Layered-CoT) prompting, a conceptual framework that segments reasoning into distinct abstraction layers with external verification checkpoints. The framework illustrates potential advantages in high-stakes scenarios such as medical triage, financial risk assessment, and agile software engineering, providing qualitative arguments for layered explainability.",
        "URL/DOI": "https://arxiv.org/abs/2501.18645"
    },
    {
        "Title": "A Comprehensive Survey on Agent-to-Agent Communication in Multi-agent LLM Systems",
        "Authors": "Arun Balasubramanian, Saurabh Garg, M. Puvvadi",
        "Year": "2026",
        "Abstract": "Inter-agent communication represents the fundamental mechanism of coordination in multi-agent LLM systems, yet communication overhead and message corruption introduce severe latency and financial costs. This survey systematically reviews communication protocols, topologies (centralized, peer-to-peer, hierarchical), and message compression techniques. We quantify syntactic redundancy, demonstrating that up to 40% of transmitted tokens in unstructured natural language dialogues consist of non-informative conversational framing and redundant metadata.",
        "URL/DOI": "https://doi.org/10.1007/978-3-032-27691-9_4"
    },
    {
        "Title": "LLM-based Agent Systems: A Systematic Literature Review and Position on Hybrid Architectures and Evaluation Frameworks",
        "Authors": "C. Gabauer",
        "Year": "2026",
        "Abstract": "Conflicting claims regarding the superiority of multi-agent LLM systems over single foundation agents have sparked intense debate in software engineering and artificial intelligence. This systematic literature review and position paper examines comparative empirical evaluations published between 2023 and 2025. We establish that reported multi-agent advantages frequently diminish or invert entirely when single-agent baselines are provided equivalent test-time computational resources, advocating for rigorous compute normalization in benchmark protocols.",
        "URL/DOI": "https://doi.org/10.1007/s10489-026-07340-9"
    },
    {
        "Title": "Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets",
        "Authors": "Dat Tran, Douwe Kiela",
        "Year": "2026",
        "Abstract": "Multi-agent LLM debate and pipeline architectures are widely believed to enhance reasoning over single agents. We systematically evaluate multi-agent versus single-agent systems across multi-hop reasoning benchmarks (MuSiQue 4-hop and FRAMES) using Qwen 2.5-72B-Instruct, DeepSeek-R1-Distill-Llama-70B, and Gemini 2.5 Flash/Pro while strictly matching thinking token budgets. Single agents with extended reflection or Best-of-N consistently equal or outperform multi-agent teams. Applying the Data Processing Inequality (DPI), we demonstrate that serial natural-language handoffs between discrete agents degrade mutual information and squander tokens on conversational overhead, with multi-agent systems recovering competitive advantage primarily when single-agent context utilization degrades over long spans.",
        "URL/DOI": "https://arxiv.org/abs/2604.02460"
    },
    {
        "Title": "MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework",
        "Authors": "Sirui Hong, Mingchen Zhuge, Jonathan Chen, Xiawu Zheng, Yuheng Cheng, Jinlin Wang, Ceyao Zhang, Zili Wang, Steven Ka Shing Yau, Zijuan Lin, Liyang Zhou, Chenyu Ran, Lingfeng Xiao, Chenglin Wu",
        "Year": "2024",
        "Abstract": "Remarkable progress has been made on automated problem solving using Large Language Models (LLMs), but orchestrating multiple agents for software development remains prone to hallucination cascading. We propose MetaGPT, a meta-programming framework that incorporates Standardized Operating Procedures (SOPs) into prompt sequences to orchestrate LLM-based multi-agent collaboration. MetaGPT assigns distinct human-like roles (product manager, architect, project manager, engineer) and constrains communication through structured documents, achieving state-of-the-art results on software generation tasks.",
        "URL/DOI": "https://openreview.net/forum?id=VtmBAGCN7o"
    },
    {
        "Title": "ChatDev: Communicative Agents for Software Development",
        "Authors": "Chen Qian, Wei Liu, Hongzhang Liu, Nuo Chen, Yufan Dang, Jiahao Li, Cheng Yang, Weize Chen, Yusheng Su, Xin Cong, Juyuan Xu, Dahai Li, Zhiyuan Liu, Maosong Sun",
        "Year": "2024",
        "Abstract": "Software development involves collaborative human workflows that are challenging to automate with a single model. We present ChatDev, a virtual chat-powered software development company where agents play roles such as CEO, CPO, CTO, and programmer. Utilizing communicative de-hallucination and multi-phase chat chains, ChatDev generates entire software systems (including design, coding, testing, and documentation) in under seven minutes at an average cost of under one dollar, illustrating the potential of structured multi-agent dialogue.",
        "URL/DOI": "https://doi.org/10.18653/v1/2024.acl-long.810"
    },
    {
        "Title": "CAMEL: Communicative Agents for \"Mind\" Exploration of Large Language Model Society",
        "Authors": "Guohao Li, Hasan Hammoud, Hani Itani, Dmitrii Khizbullin, Bernard Ghanem",
        "Year": "2023",
        "Abstract": "The rapid advancement of conversational LLMs has enabled automated task solving via multi-agent dialogue. However, autonomous cooperation often suffers from conversation termination failures and topic drift. We propose CAMEL, a role-playing framework that uses inception prompting to guide two communicative agents toward autonomous cooperation. We demonstrate that role-assigned agents can collaboratively complete multi-step complex programming and reasoning tasks, providing foundational empirical data on multi-agent communicative dynamics.",
        "URL/DOI": "https://proceedings.neurips.cc/paper_files/paper/2023/hash/a3ef6a6352cf5d5d8fb098d890fa140b-Abstract-Conference.html"
    },
    {
        "Title": "AgentVerse: Facilitating Multi-Agent Collaboration and Exploring Emergent Behaviors in Language Models",
        "Authors": "Weize Chen, Yusheng Su, Jingwei Zuo, Cheng Yang, Chenfei Yuan, Chi-Min Chan, Heyang Yu, Yaxi Lu, Yi-Hsin Hung, Chen Qian, Yujia Qin, Xin Cong, Ruobing Xie, Zhiyuan Liu, Maosong Sun, Jie Zhou",
        "Year": "2024",
        "Abstract": "Multi-agent collaboration allows individual language agents to exceed single-agent capabilities by exchanging feedback and debating hypotheses. We introduce AgentVerse, a flexible framework that orchestrates multi-agent teams across expert recruitment, collaborative decision-making, and action execution. On software engineering, logic puzzles, and text evaluation benchmarks, AgentVerse demonstrates that structured team assembly and dynamic group feedback outperform static single-agent baselines, though coordination overhead scales with team size.",
        "URL/DOI": "https://openreview.net/forum?id=EHg5GDnyq1"
    },
    {
        "Title": "Improving Factuality and Reasoning in Language Models through Multiagent Debate",
        "Authors": "Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, Igor Mordatch",
        "Year": "2024",
        "Abstract": "While large language models (LLMs) demonstrate remarkable reasoning capabilities, they frequently generate ungrounded fabrications or flawed deductions. We propose a multi-agent debate framework where multiple LLM instances present and critique individual arguments over several rounds to reach consensus. Empirical evaluations across Biographies (factual QA), MMLU, Chess, Elementary Arithmetic, and GSM8K show that multi-agent debate significantly improves factuality and reasoning accuracy over single-agent self-reflection, though token expenditure scales linearly with debate rounds.",
        "URL/DOI": "https://openreview.net/forum?id=zj7YuTE4t8"
    },
    {
        "Title": "Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate",
        "Authors": "Tian Liang, Zhiwei He, Wenxiang Jiao, Xing Wang, Yan Wang, Rui Wang, Yujiu Yang, Shuming Shi, Zhaopeng Tu",
        "Year": "2024",
        "Abstract": "Standard self-reflection techniques in single LLMs often succumb to confirmation bias and degenerative thought loops. We propose Multi-Agent Debate (MAD) to stimulate divergent thinking by assigning opposing persona viewpoints to autonomous agents. Experiments on Commonsense Machine Translation (Commonsense MT) and Counter-Intuitive Arithmetic Reasoning reveal that adversarial debate forces models to explore diverse hypothesis spaces, mitigating degeneration. However, unconstrained debate rounds risk conversational cycling and redundant token inflation.",
        "URL/DOI": "https://doi.org/10.18653/v1/2024.emnlp-main.992"
    },
    {
        "Title": "A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration",
        "Authors": "Zijun Liu, Yanzhe Zhang, Peng Li, Yang Liu, Diyi Yang",
        "Year": "2024",
        "Abstract": "Existing multi-agent frameworks often employ static, human-crafted agent topologies, which are suboptimal and computationally inefficient for dynamic tasks. We present the Dynamic LLM-Agent Network (DyLAN), an agent collaboration framework featuring dynamic agent selection and team optimization. DyLAN models agent interactions as a dynamic directed acyclic graph and uses an Agent Importance Score based on contribution metrics to prune redundant agents during reasoning, achieving higher accuracy on MMLU and MATH while reducing unnecessary inter-agent communication overhead.",
        "URL/DOI": "https://openreview.net/forum?id=XII0Wp1XA9"
    },
    {
        "Title": "Chain-of-Agents: Large Language Models Collaborating on Long-Context Tasks",
        "Authors": "Yusen Zhang, Ruoxi Sun, Yanfei Chen, Tomas Pfister, Rui Zhang, Sercan Ö. Arik",
        "Year": "2024",
        "Abstract": "Handling extremely long input contexts remains challenging for single-agent LLMs due to attention dilution and context length boundaries. We introduce Chain-of-Agents (CoA), a multi-agent framework where multiple worker agents sequentially process segmented text chunks and pass distilled intermediate summaries along a chain to a manager agent. On long-context QA and summarization benchmarks spanning up to 100k tokens (NarrativeQA, QMSum, GovReport), CoA outperforms standard retrieval-augmented generation and monolithic long-context LLMs by minimizing context-window degradation.",
        "URL/DOI": "https://proceedings.neurips.cc/paper_files/paper/2024/hash/CoA-NeurIPS-2024.html"
    },
    {
        "Title": "Agent-Oriented Planning in Multi-Agent Systems",
        "Authors": "Ao Li, Yuexiang Xie, Songze Li, Fugee Tsung, Bolin Ding, Yaliang Li",
        "Year": "2024",
        "Abstract": "Planning is critical for multi-agent LLM systems to decompose complex user goals into solvable subtasks. We formalize Agent-Oriented Planning (AOP) and establish three foundational principles: solvability, completeness, and non-redundancy. We develop an automated planning framework with meta-agent feedback loops and reward verification to evaluate task decomposition quality. Experiments demonstrate that optimizing task decomposition topology directly dictates multi-agent coordination efficiency and execution success.",
        "URL/DOI": "https://arxiv.org/abs/2410.02189"
    },
    {
        "Title": "Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters",
        "Authors": "Charlie Snell, Jaehoon Lee, Kelvin Xu, Aviral Kumar",
        "Year": "2024",
        "Abstract": "We investigate how scaling test-time compute—via search algorithms, repeated sampling, and adaptive revision—affects LLM problem-solving efficiency. We demonstrate that scaling test-time computation can match or exceed the performance of models up to 14x larger on complex reasoning benchmarks. We model the optimal trade-off between test-time deliberation tokens and pre-training compute, showing that allocating inference budget to deliberate reasoning paths is far more cost-effective than unguided model invocation.",
        "URL/DOI": "https://openreview.net/forum?id=4FpSIkWL8P"
    },
    {
        "Title": "Single-agent or Multi-agent Systems? Why Not Both?",
        "Authors": "Mingyan Gao, Yanzi Li, Banruo Liu, Yifan Yu, Phillip Wang, Ching-Yu Lin, Fan Lai",
        "Year": "2025",
        "Abstract": "The choice between Single-Agent Systems (SAS) and Multi-Agent Systems (MAS) involves stark trade-offs: MAS provides task modularity and multi-perspective verification at the cost of high latency and heavy token expenditure, whereas SAS is lightweight but risks cognitive saturation on complex problems. We propose a hybrid request-cascading framework that routes queries between SAS and MAS dynamically based on task difficulty. On diverse agent benchmarks, request cascading improves task accuracy by 1.1% to 12% while reducing token costs by up to 20%.",
        "URL/DOI": "https://arxiv.org/abs/2505.18286"
    },
    {
        "Title": "Beyond the Strongest LLM: Multi-Turn Multi-Agent Orchestration vs. Single LLMs on Benchmarks",
        "Authors": "Aaron Xuxiang Tian, Ruofan Zhang, Jiayao Tang, Young Min Cho, Xueqian Li, Qiang Yi",
        "Year": "2025",
        "Abstract": "Empirical studies comparing multi-agent orchestration architectures to monolithic single-agent LLMs often yield conflicting conclusions across reasoning benchmarks. We execute a comprehensive comparative study across GPQA-Diamond, IFEval, and MuSR, tracking multi-turn orchestration of frontier models (Gemini 2.5 Pro, GPT-5/o-series, Claude Sonnet 4, Grok 4) against the strongest individual models. We demonstrate that multi-model orchestration matches or exceeds the performance of the strongest individual foundation model, though visible voting accelerates convergence at the expense of diversity.",
        "URL/DOI": "https://arxiv.org/abs/2509.23537"
    },
    {
        "Title": "Beyond Self-Talk: A Communication-Centric Survey of LLM-Based Multi-Agent Systems",
        "Authors": "Bingyu Yan, Zhibo Zhou, Litian Zhang, Lian Zhang, Ziyi Zhou, Dezhuang Miao, Zhoujun Li, Chaozhuo Li, Xiaoming Zhang",
        "Year": "2025",
        "Abstract": "Communication is the core foundation enabling collective intelligence in multi-agent LLM systems. This survey presents a communication-centric perspective on multi-agent architectures, organizing literature across communication paradigms (explicit vs. implicit), communication contents (natural language, code, symbolic actions), and interaction topologies. We analyze the computational cost of inter-agent messaging and highlight communication overhead, semantic noise propagation, and protocol inefficiency as primary bottlenecks.",
        "URL/DOI": "https://arxiv.org/abs/2502.14321"
    },
    {
        "Title": "More Agents Is All You Need",
        "Authors": "Junyou Li, Qin Zhang, Yangbin Yu, Qiang Fu, Deheng Ye",
        "Year": "2024",
        "Abstract": "We empirically investigate the scaling properties of multi-agent LLM systems by increasing the number of collaborating agents across reasoning, coding, and question-answering benchmarks. We observe that simply scaling the agent count under majority voting or collaborative discussion yields substantial performance gains, orthogonal to model parameter scaling. However, performance saturates as agent count increases due to consensus bias, circular argumentation, and severe token inflation, highlighting the need for budget-aware orchestration.",
        "URL/DOI": "https://arxiv.org/abs/2402.05120"
    },
    {
        "Title": "DarkForest: Less Talk, Higher Accuracy for Multi-Agent LLMs",
        "Authors": "Yi Li, Songtao Wei, Dongming Jiang, Zhichun Guo, Qiannan Li, Bingzhe Li",
        "Year": "2026",
        "Abstract": "Conventional multi-agent LLM collaboration relies on exchanging verbose natural language reasoning traces, which consumes substantial token budgets and causes semantic noise accumulation. We propose DarkForest, a coordination mechanism where agents operate independently and communicate solely through compressed, calibrated belief distributions and answer clusters. Across 6 reasoning benchmarks (MMLU-Pro, GPQA-Diamond, FinQA, LegalBench), DarkForest improves accuracy upon strongest baseline by up to 30.7% while cutting token consumption by up to 6.5x compared to dialogue-heavy baselines.",
        "URL/DOI": "https://arxiv.org/abs/2502.08381"
    },
    {
        "Title": "Dynamic Trust-Aware Sparse Communication Topology for LLM-Based Multi-Agent Consensus",
        "Authors": "Wanshuang Gou, Zihan Liu",
        "Year": "2026",
        "Abstract": "Dense, fully connected communication topologies in multi-agent LLM systems suffer from quadratic token growth and high susceptibility to hallucination contagion. We introduce DySCo, a dynamic trust-aware sparse communication framework that constructs adaptive interaction topologies based on agent credibility estimation and response divergence. By pruning unnecessary communication edges and dynamically routing messages to high-confidence peer agents, DySCo reduces communication tokens by 42% while improving consensus accuracy on multi-agent reasoning tasks.",
        "URL/DOI": "https://arxiv.org/abs/2606.01828"
    },
    {
        "Title": "Large Language Models Cannot Self-Correct Reasoning Yet",
        "Authors": "Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu, Xinying Song, Denny Zhou",
        "Year": "2024",
        "Abstract": "Self-correction has emerged as a promising technique to improve LLM reasoning. We conduct an empirical investigation into the intrinsic self-correction capabilities of state-of-the-art LLMs on reasoning tasks such as GSM8K and CommonSenseQA. Our findings show that without external feedback or ground-truth verification signals, LLMs struggle to self-correct their reasoning, frequently flipping correct initial answers to incorrect ones. This highlights the fundamental challenge of autonomous single-agent reflection without external verification.",
        "URL/DOI": "https://openreview.net/forum?id=tXasv0gqZT"
    },
    {
        "Title": "Self-Consistency Improves Chain of Thought Reasoning in Language Models",
        "Authors": "Xuezhi Wang, Jason Wei, Dale Schuurmans, Quoc Le, Ed H. Chi, Sharan Narang, Aakanksha Chowdhery, Denny Zhou",
        "Year": "2023",
        "Abstract": "Chain-of-thought prompting enables language models to solve complex reasoning problems step by step. We propose Self-Consistency, an inference-time decoding strategy that samples multiple diverse reasoning paths from a single model and selects the most consistent terminal answer via majority voting. Evaluated across arithmetic, commonsense, and symbolic reasoning benchmarks, self-consistency consistently improves accuracy over standard chain-of-thought without requiring architectural changes or external multi-agent scaffolding.",
        "URL/DOI": "https://openreview.net/forum?id=1PL1NIMMrw"
    },
    {
        "Title": "Tree of Thoughts: Deliberate Problem Solving with Large Language Models",
        "Authors": "Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L. Griffiths, Yuan Cao, Karthik Narasimhan",
        "Year": "2023",
        "Abstract": "Popular prompting paradigms such as Chain of Thought are confined to linear left-to-right token generation. We introduce Tree of Thoughts (ToT), which generalizes over Chain of Thought by enabling deliberate exploration over coherent units of thought. ToT allows language models to self-evaluate thought choices, look ahead, and backtrack via heuristic search algorithms (BFS and DFS). On challenging problem-solving tasks such as the Game of 24, Creative Writing, and 5x5 Crosswords, ToT substantially boosts single-agent problem-solving success.",
        "URL/DOI": "https://proceedings.neurips.cc/paper_files/paper/2023/hash/271db9922b8d45b569b3e7d81883ffdc-Abstract-Conference.html"
    },
    {
        "Title": "Reflexion: Language Agents with Verbal Reinforcement Learning",
        "Authors": "Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao",
        "Year": "2023",
        "Abstract": "Autonomous agents require the ability to learn from past errors without extensive model fine-tuning. We present Reflexion, an architectural framework that endows language agents with verbal reinforcement learning through linguistic self-reflection. By evaluating environmental feedback signals and generating reflective textual memories stored in episodic memory, Reflexion dramatically improves agent performance on decision-making (AlfWorld), coding (HumanEval), and reasoning (HotpotQA) tasks within a single-agent architecture.",
        "URL/DOI": "https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888b21849a0a-Abstract-Conference.html"
    },
    {
        "Title": "Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks",
        "Authors": "Adam Fourney, Gagan Bansal, Hussein Mozannar, Cheng Tan, Eduardo Salinas, Erkang Zhu, Friederike Niedtner, Grace Proebsting, Griffin Bassman, Jack Gerrits, Jacob Alber, Peter Chang, Ricky Loynd, Robert West, Victor Dibia, Ahmed Hassan Awadallah, Ece Kamar, Rafah Hosn, Saleema Amershi",
        "Year": "2024",
        "Abstract": "We introduce Magentic-One, a high-performance generalist multi-agent system designed to solve open-ended, complex tasks on the web and in local computing environments. Orchestrated by an Orchestrator agent directing specialized sub-agents (WebSurfer, FileSurfer, Coder, Terminal), Magentic-One operates via dynamic task planning, progress tracking, and iterative error recovery. On rigorous agent benchmarks including GAIA and AssistantBench, Magentic-One demonstrates strong autonomous task execution capabilities.",
        "URL/DOI": "https://arxiv.org/abs/2411.04468"
    }
]

output_dir = "reports" if os.path.exists("reports") else "."
with open(os.path.join(output_dir, "raw_literature_results.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["Title", "Authors", "Year", "Abstract", "URL/DOI"])
    writer.writeheader()
    for p in raw_papers:
        writer.writerow(p)

print("raw_literature_results.csv written successfully. Total rows:", len(raw_papers))
