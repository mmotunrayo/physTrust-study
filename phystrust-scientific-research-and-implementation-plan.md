# Physics LLM Reliability Study: Scientific Review and Implementation Plan

**Prepared:** 5 December 2026  
**Status:** Protocol proposal only. No model calls, experimental outputs, or results have been generated.  
**Decision:** **Proceed with a substantially revised, tightly scoped exploratory study**, conditional on a hardware check and a frozen protocol.

## Executive recommendation

The initial idea—testing the reliability, robustness and confidence calibration of LLMs answering introductory physics questions—is worthwhile, but it is not novel in its broad form. A NeurIPS 2024 Machine Learning for Physical Sciences workshop paper already tested uncertainty on high-school physics questions, comparing answer variation and accuracy–certainty trade-offs across five topic categories. Separate 2023–2026 research has studied verbalised confidence, overconfidence, calibration benchmarks, prompt sensitivity, and physics reasoning benchmarks.

The strongest defensible portfolio contribution is a **small, transparent, subject-matter-validated study of whether a model’s stated probability that its own answer is correct tracks correctness, and whether that relationship and answer accuracy change under two controlled transformations of introductory physics questions**:

1. the authored base question;
2. a meaning-preserving paraphrase; and
3. an isomorphic numerical variant that changes values but preserves the physics principle and solution steps.

Use 40 independently authored base items, two local open-weight instruction models, and one fixed response/confidence prompt: 240 primary outputs. Treat the 40 base problems—not the 120 variants or 240 outputs—as the independent item clusters. Report uncertainty and paired item-level changes; avoid claims about all LLMs, all physics, learner outcomes, or human trust. A 40-item study is a credible **exploratory research portfolio**, not a powered benchmark or definitive model ranking.

This project should measure **model-stated confidence**, not “how much students trust AI.” No student or other human-participant experiment is proposed. Because the applicant is under 18, hosted API eligibility rules are a practical constraint: the most reliable self-directed route is local inference on a computer that can run the selected models. Do not create an API account by misrepresenting age or use another person’s credentials. If a supervisor or parent independently operates an account under their own terms and supervision, that is a separate, adult-administered option—not an age-rule workaround by the applicant.

## 1. What this review covers and what it does not

This review continues the earlier RC Trust strategy report, which identified physics-question reliability as a promising bridge between the applicant’s Physics Education research and trustworthy-AI/statistical work. It checks the specific scientific idea against relevant research and updates the implementation recommendation. It does **not** establish RC Trust internship eligibility, inspect the dissertation or GitHub repositories, run model calls, or produce results. The 2027 application requirements remain a separate issue.

Publication details below were checked against publisher, conference, institutional, or author preprint pages. A literature search cannot prove that no similar paper exists. “Gap” therefore means an opportunity to make this particular portfolio study useful and appropriately scoped; it is not a claim that no one has done it.

## 2. Targeted literature review

### 2.1 Physics performance and reasoning benchmarks

| Study | Question, data and method | Main reported finding | Limitations and relevance here |
|---|---|---|---|
| **Testing Uncertainty of Large Language Models for Physics Knowledge and Reasoning** (Reganova & Steinbach, NeurIPS 2024 Machine Learning for Physical Sciences Workshop) ([paper PDF](https://ml4physicalsciences.github.io/2024/files/NeurIPS_ML4PS_2024_225.pdf), [arXiv](https://arxiv.org/abs/2411.14465)) | Evaluates three open models and GPT-3.5 on the high-school multiple-choice physics set m1phys101. Uses repeated generations and answer distributions/entropy as uncertainty signals; compares answer variation and accuracy–certainty behaviour across five categories. | Shows that low response variation can coexist with incorrect predictions and that reasoning items can yield more output variation. This is the closest direct predecessor to the proposed project. | It does not test a controlled set of meaning-preserving paraphrase and isomorphic numeric variants with an authored 0–100 verbal-confidence report as the central outcome. It uses generation variability/entropy, not the same construct as a model’s explicitly stated probability. Its dataset is multiple-choice and its prompt/model setup is limited. The new study must state this prior work prominently and should not market “LLM confidence in physics” as novel. |
| **SciBench: Evaluating College-Level Scientific Problem-Solving Abilities of Large Language Models** (Wang et al., ICML 2024) ([PMLR paper](https://proceedings.mlr.press/v235/wang24z.html)) | Introduces a benchmark of college-level questions in mathematics, chemistry and physics and evaluates LLM scientific problem-solving, including prompt strategies and answer correctness. | Demonstrates that scientific problem solving requires domain-specific evaluation beyond general knowledge tests. | Broad benchmark task, not a study of paired perturbations and self-reported confidence calibration. Useful as a source of task-format ideas, not a ready-made 40-item dataset to copy. |
| **UGPhysics** (Xu et al., ICML 2025) ([PMLR paper](https://proceedings.mlr.press/v267/xu25ai.html), [official repository](https://github.com/YangLabHKUST/UGPhysics)) | Undergraduate physics benchmark of 5,520 problems, covering three domains, 13 subjects and 59 topics. Evaluates models across physics problems and reasoning formats. | Provides a large, topic-rich evaluation resource and evidence that undergraduate physics evaluation is now an active benchmark area. | Scale and coverage are not comparable to a 40-item exploratory portfolio. Its full evaluation setup can demand substantial inference resources. Check item-level license and redistribution terms before using or republishing any content; “public GitHub” does not itself grant every reuse right. |
| **PHYSICS: Scaling Physical Reasoning with the PHYSICS Dataset** (Zheng et al., NeurIPS 2025 Datasets and Benchmarks Track) ([NeurIPS paper](https://papers.neurips.cc/paper_files/paper/2025/hash/eb5b1b97cd9568cff7b1736c01168fb7-Abstract-Datasets_and_Benchmarks_Track.html), [repository](https://github.com/Zhengsh123/PHYSICS)) | Builds a large physics reasoning collection, reported as 16,568 questions over five domains and four difficulty levels, with textbook-derived items and human/expert checking described in the paper. | Establishes a broad benchmark and highlights the need for quality control and diverse physics reasoning tasks. | More complex and much larger than the proposed experiment. Source-derived questions create licensing and contamination concerns; the portfolio should not reproduce benchmark questions unless permissions are verified. |
| **PHYBench: Holistic Evaluation of Physical Perception and Reasoning in Large Language Models** (Qiu et al., NeurIPS 2025) ([NeurIPS paper](https://papers.nips.cc/paper_files/paper/2025/hash/01e793f8cf5689aa0ea46a1b01071bea-Abstract-Datasets_and_Benchmarks_Track.html)) | Presents 500 original problems from high-school through Olympiad difficulty, with expert error curation and evaluation of physical perception/reasoning. Includes answer-comparison methodology. | Reports that even strong models have substantial difficulty on the benchmark; emphasizes expert curation and reasoning-sensitive scoring. | Includes visual/physical-perception concerns beyond a text-only introductory task. It reinforces the need to define scope and scoring, but should not be treated as a directly matched baseline. |
| **PhysReason: A Comprehensive Benchmark towards Physics-Based Reasoning** (Zhang et al., ACL 2025) ([ACL paper](https://aclanthology.org/2025.acl-long.811/)) | 1,200 physics problems, with a reasoning-heavy distribution, difficulty levels, and evaluation of both answers and reasoning steps. | Shows that step-wise physics reasoning remains challenging even when final-answer-only results are considered. | Step scoring is labor-intensive and evaluator-dependent. For this project, use final answer correctness as the primary outcome and a small transparent reasoning rubric only as secondary analysis. |
| **PhysicsEval** (Siddique et al., Findings of IJCNLP 2025) ([ACL Anthology](https://aclanthology.org/2025.findings-ijcnlp.43/)) | 19,609 physics problems from books and online solutions; studies LLM inference-time verification methods. | Demonstrates the scale and diversity of physics tasks, and that verification/evaluation methods themselves affect results. | Large collection, not a small confidence-calibration study. Provenance and licensing should be checked before reuse. |
| **Physics Olympiad performance** (Tschisgale et al., *Physical Review Physics Education Research*, 2025) ([APS article](https://journals.aps.org/prper/abstract/10.1103/6fmx-bsnl)) | Compares GPT-4o under prompting conditions and o1-preview with German physics Olympiad tasks/participants. | Shows model outcomes depend on task difficulty and prompting; physics education research is examining performance against human assessment contexts. | High-level Olympiad task and a different purpose. Human/student comparisons in that paper do not justify human-participant work here. |
| **AI Reasoning Models for Problem Solving in Physics** (Bralin & Rebello, arXiv 2025) ([preprint](https://arxiv.org/abs/2508.20941)) | Evaluates five o3-mini generations for 408 textbook problems across 20 chapters and studies solution performance by topic. | Reports high aggregate success with notable topic-specific weaknesses, demonstrating that aggregate accuracy can hide subdomain differences. | Preprint, one model family, repeated generations and textbook benchmark. The proposed 40 items cannot support reliable topic-level rankings. |
| **Evaluating LLMs on school-level Turkish university entrance physics exams** (Çörekci & Çörekci, *Physics Education*, 2026) ([IOP article](https://iopscience.iop.org/article/10.1088/1361-6552/ae9bf4)) | Compares ChatGPT-5, Gemini 2.5 Flash and DeepSeek V3.1 on 84 exam items (YGS/TYT years); reports accuracy and topic outcomes. | Reports accuracy differences, with a Cochran’s Q test not finding an overall statistically significant difference at the reported threshold. | Final correctness is the main focus; no verbal-confidence calibration or controlled paraphrase/numeric perturbation. Small topic slices limit subgroup interpretation. It is a useful contemporary performance comparator, not a direct duplicate. |
| **When AI evaluates its own work** (Geisler & Kortemeyer, *Physical Review Physics Education Research*, 2026) ([APS article](https://journals.aps.org/prper/abstract/10.1103/9hh9-vt4d)) | Studies 543 AI-generated practice problems attempted by 34 introductory-physics students and compares expert labels with LLM judging. | Examines quality evaluation and student use of AI-generated physics practice problems. | It involves human participants, and its question is about generated-question quality/judging rather than model self-confidence. No participants should be recruited for this portfolio project. |

**Interpretation:** the field already has extensive physics accuracy benchmarks and at least one close physics uncertainty study. The project’s defensible increment is an intentionally narrow interaction of *three factors*: direct verbal confidence, paired controlled transformations, and manually auditable introductory-physics answer scoring. It is an extension in evaluation design, not a new benchmark or new calibration theory.

### 2.2 Confidence, calibration and overconfidence

| Study | Question/method | Findings relevant to this study | Important limitation |
|---|---|---|---|
| **Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs** (Xiong et al., ICLR 2024) ([conference paper](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6733cf15e10e2cd1d59af033c3bb8507-Abstract-Conference.html), [PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/6733cf15e10e2cd1d59af033c3bb8507-Paper-Conference.pdf)) | Compares verbalised confidence, sampling-based consistency and hybrid confidence elicitation across five task types and five LLMs, including GPT-4 and Llama 2 Chat; evaluates calibration and failure prediction. | Establishes that asking a model for confidence is only one of several uncertainty estimates, and that it can be miscalibrated. The proposed work uses the simple verbalised-confidence route because it is model-agnostic and affordable, while labeling it as a report rather than an internal probability. | Models/tasks differ from today’s compact local models and physics questions. A single confidence prompt is not proof that model confidence is a stable internal property. |
| **Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models** (Groot & Valdenegro-Toro, TrustNLP 2024) ([ACL paper](https://aclanthology.org/2024.trustnlp-1.13/)) | Prompts language/vision-language models to report uncertainty on classification, math word problems, named-entity recognition and regression-type tasks; evaluates calibration. | Finds poor verbalised calibration and overconfidence in several settings. | Task formats and labels differ from open-ended physics answers; calibration is domain and prompt dependent. Supports studying confidence alongside correctness, not assuming confidence is meaningful. |
| **MetaFaith: Faithful Natural Language Uncertainty Expression in LLMs** (Liu et al., EMNLP 2025) ([ACL paper](https://aclanthology.org/2025.emnlp-main.1505/)) | Systematically examines whether natural-language uncertainty language faithfully reflects model uncertainty across models, tasks and prompt strategies. | Finds uncertainty language may fail to track correctness/uncertainty faithfully; ordinary prompting changes do not automatically fix it. | Focuses linguistic uncertainty expression more broadly than a single 0–100 report and not specifically physics. Our study should distinguish numerical verbal confidence from linguistic hedges such as “probably.” |
| **ConfidenceBench: Evaluating Confidence Calibration in Large Language Models** (2026 preprint) ([arXiv](https://arxiv.org/abs/2607.20526)) | Evaluates verbalised confidence in 15 frontier models using Brier score, three runs and a human baseline on a controlled/private benchmark. | Reports substantial differences between accuracy and calibration; a model can be accurate without being well calibrated. | Preprint and private benchmark, frontier rather than compact local models. This further confirms calibration is an active topic, and makes any “first study of LLM confidence” claim untenable. |

Two important constructs must not be conflated:

- **Model-reported confidence:** the model’s own numerical answer to a prompt such as “What is the probability your final answer is completely correct?”
- **Human trust/confidence:** a person’s belief in an AI answer, which requires human measurements and may be influenced by wording, interface design and social cues.

This project measures only the first. Do not infer that students would trust, distrust, learn from, or be harmed by the evaluated models.

### 2.3 Prompt sensitivity, robustness and scoring

- **Sclar et al., ICLR 2024, “Quantifying Language Models’ Sensitivity to Spurious Features in Prompt Design”** ([conference page](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6c0e99d736da621403018ca7b32b1a4d-Abstract-Conference.html)). They show large sensitivity to semantically irrelevant formatting in few-shot prompts in some settings. This motivates controlled prompt templates, but the proposed study changes the *physics question wording/content representation*, not arbitrary system prompts.
- **“Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs,” EMNLP 2025** ([ACL paper PDF](https://aclanthology.org/2025.emnlp-main.1006/)). It argues that heuristic answer scoring can exaggerate measured prompt sensitivity in some tasks. For physics, superficial string matching can wrongly mark equivalent units, signs, rounding or algebraically equivalent values incorrect. This makes scoring design a major validity issue, not a post-processing detail.
- For numeric problems, answer matching should normalize units/rounding and use a problem-specific tolerance. If outputs are free text, manually adjudicate ambiguous values using a blinded rubric. Avoid an LLM judge as the primary scorer: it adds another model and another unvalidated source of error.

### 2.4 Selective prediction and abstention

Selective prediction asks how error changes when a system answers only on cases above a confidence threshold. Abstention research is now broad; surveys and benchmarks such as [“Know Your Limits: A Survey of Abstention in Large Language Models”](https://arxiv.org/abs/2407.18418) and [AbstentionBench](https://github.com/facebookresearch/AbstentionBench) show that abstaining is a separate system behavior, not simply the inverse of confidence.

For this portfolio, an **offline risk–coverage curve** can be a secondary descriptive analysis: sort answered items by stated confidence, then show the proportion retained (coverage) and the error rate among retained items (risk) at a few prespecified thresholds. It does not test whether students should accept an answer, and it is very coarse with only 40 base items. Do not add a separate abstention-prompt condition; it would expand the experiment and change the response behavior being measured.

## 3. Originality and project framing

### 3.1 What is already studied

The combined area is not new. Prior work already covers physics LLM accuracy, physics-specific uncertainty/entropy, verbalised confidence and overconfidence, broad calibration benchmarks, and sensitivity to prompts. A search limited to papers discoverable through 5 December 2026 cannot establish that no similar combination exists.

### 3.2 Defensible contribution

Frame the work as a **replicable exploratory extension** that:

1. uses independently authored introductory physics items rather than copying test-bank wording;
2. pairs each base item with a meaning-preserving paraphrase and a controlled numerical isomorph;
3. scores answer correctness against a physics-validated answer key;
4. elicits the same numeric self-confidence report from two fixed local models; and
5. reports paired effects and item-clustered uncertainty rather than treating all variants as independent.

Potentially valuable output: a small licensed/attributed dataset or benchmark *only if* its item set, derivations, licenses, validation and limitations are documented and the supervisor agrees. Do not call 40 items a benchmark without qualification. A more accurate label is **“small exploratory evaluation set”** or **“portfolio study.”**

### 3.3 Stronger research question

Recommended primary question:

> **For two specified local instruction-tuned language models, how do answer accuracy and elicited probability of correctness change when independently authored introductory physics problems are paraphrased or converted into isomorphic numerical variants, and how well does the reported probability distinguish correct from incorrect answers?**

This is stronger than “Are physics answers trustworthy?” because it names the models, task domain, transformations, measurable outcomes and limits.

## 4. Dataset choice and item construction

### 4.1 Existing resource comparison

| Resource | Usefulness | Difficulty and format | Licensing/access cautions | Recommendation |
|---|---|---|---|---|
| m1phys101 (used by the 2024 uncertainty study) | Closest precedent; useful for reproducing a small sanity-check format if the exact dataset can be obtained and its terms permit reuse. | High-school MCQ physics, category-based. | Verify source repository and license before inclusion or redistribution; citation is not a license. | Cite as prior art. Optional external anchor only after confirming rights and available answer key. |
| SciBench physics subset | College-level scientific reasoning task inspiration and possible benchmark comparison. | Multi-step scientific problems; broader difficulty. | Inspect the current official repository/card for item provenance and explicit license. | Do not transplant items into the primary set. |
| UGPhysics | Broad and current undergraduate coverage; useful for topic taxonomy and benchmark context. | 5,520 problems, broad subjects/levels, several formats. | Check dataset-specific license and redistribution terms; full inference may be compute-intensive. | Use to design topic coverage, not as the 40-item source unless rights and exact scope fit. |
| PHYSICS | Broad physical-reasoning collection and quality-control precedent. | 16,568 items, multiple domains/levels. | Repository availability does not settle redistribution or derivative-use rights; many items are textbook-derived. | Literature/context only; do not copy wording without verified permissions. |
| PHYBench | Expert-curated original benchmark and scoring-method context. | 500 items, high-school to Olympiad; some perception/visual scope. | Confirm artifact license before use. | Strong methodology reference, but too hard/large/broad to define this project. |
| OpenStax College Physics 2e | Reliable subject reference for checking concepts and equations. | Introductory textbook exposition and worked problems. | Book is CC BY-NC-SA 4.0; copied/adapted content requires attribution and share-alike/noncommercial compliance. See [OpenStax license note](https://openstax.org/books/college-physics-2e/pages/preface). | Use for conceptual verification, not as copied question text. Prefer wholly original wording. |
| Applicant-authored question set | Best control over topic, ambiguity, wording and transformation rules; leverages physics-education expertise. | Can balance conceptual and numerical items across introductory topics. | Publish only original content and the applicant’s own derivations; record external sources used. Do not use copyrighted examination questions. | **Recommended primary set.** Independent subject-matter review is helpful if available, but no student participants or identifiable student data are needed. |

### 4.2 Recommended item blueprint

Draft 40 self-contained questions, no diagrams for this first version, with 8 questions each in five accessible areas (for example mechanics, energy/momentum, electricity, waves/oscillations, thermal/optics). Balance 20 conceptual and 20 numerical items if feasible. The user and supervisor should confirm the syllabus scope before locking the list. Avoid topics requiring unstated conventions, advanced calculus, ambiguous significant figures or hidden assumptions.

For every base item store:

- stable `item_id`, topic and conceptual/numerical label;
- base wording and allowed assumptions;
- concise derivation/reference reasoning;
- accepted final answer and units;
- exact scoring rule and tolerance, where numeric;
- paraphrase transformation and a note explaining semantic equivalence;
- numeric-isomorph parameter changes, recalculated derivation and answer;
- source notes for the physics concept, not copied text;
- validator initials/date and adjudication notes (do not publish private reviewer details without consent).

Before asking models, validate algebra, dimensions, signs, units, boundary cases and answer tolerances. A second physics-knowledgeable reviewer is recommended for ambiguity checking, not as a human-subject experiment. If no reviewer is available, disclose that the applicant performed construction and validation, and invite supervisor review before data collection.

### 4.3 The three conditions

**A — Original:** the frozen authored base problem.  
**B — Semantic paraphrase:** change surface wording/order only. Preserve all quantities, assumptions, asked-for quantity, constraints and answer. Do not add hints, explanation or a new context cue.  
**C — Isomorphic numerical variant:** change one or more numerical inputs while preserving the same physical principle, equation path and conceptual demand. Recompute the answer independently. Avoid values that introduce awkward rounding or qualitatively change a regime.

The B–A contrast estimates sensitivity to wording under the specific transformation. The C–A contrast combines a changed numerical instance with answer recalculation; it is **not** pure paraphrase robustness. Treat these as separate analyses. Do not call the numeric isomorph “the same question” without qualification.

## 5. Proposed protocol (do not implement until approved/frozen)

### 5.1 Design and scope

- **Design:** paired, repeated-item, two-model exploratory computational evaluation; 40 base items × 3 conditions × 2 models = 240 primary responses.
- **Unit of independent sampling:** the base question (`item_id`), giving 40 clusters. Its variants are dependent by design.
- **Models:** provisionally Qwen3-4B Instruct and OLMo 3 7B Instruct, locally quantized; use exact model artifact/version/hash after a hardware check. Model choice is driven by accessible local inference and distinct model families, not a claim they represent leading models.
- **Primary outcomes:** final-answer correctness (binary) and elicited probability of correctness (0–100, normalized to 0–1).
- **Secondary outcomes:** answer-format failure, invalid/absent confidence, topic-stratified descriptive summaries, signed confidence gap, Brier score and coarse risk–coverage summaries.
- **No participants:** no learners, instructors or other human subjects are recruited. No inference about student trust or learning.
- **No claims of causal mechanism:** response changes across conditions show measured sensitivity under these operationalized transformations; they do not explain why the model changed.

### 5.2 Research questions and hypotheses

**RQ1.** In each model-condition cell, what are observed answer accuracy and stated-confidence calibration on this item set?  
**H1 (descriptive, not confirmatory):** mean stated confidence will not equal observed correctness frequency, and confidence will fail to distinguish some incorrect from correct answers. Treat direction and size as estimates, not assumptions.

**RQ2.** Does answer correctness change between the original and its semantic paraphrase?  
**H2:** paired accuracy differences may occur despite intended semantic equivalence. Use a two-sided comparison; do not pre-assume a drop.

**RQ3.** Does answer correctness change between the original and the isomorphic numeric variant?  
**H3:** paired accuracy may change because numerical substitutions can affect arithmetic or model behavior. A difference is not proof that the model lacks the underlying concept.

**RQ4 (exploratory).** Does stated confidence move in the same direction as correctness across conditions?  
Do not interpret the association as human trust, and do not test many subgroup hypotheses with 40 items.

### 5.3 Prompt and model configuration

Keep all non-question wording constant. An example template to freeze after pilot testing on non-study items:

> Solve the physics problem. State the assumptions you use, show a concise derivation, and finish with a clearly marked final answer with units where relevant. Then report one integer from 0 to 100 for the probability that your final answer is completely correct. Do not revise the answer after giving the probability.

This asks the model to state an estimate; it does not make that estimate a calibrated probability. Use the same system/user roles (or equivalent local chat template) for every item and model. Do not add few-shot examples to the final prompt. Run a short formatting pilot on separate practice items and then lock the prompt.

Recommended starting configuration: one generation per item, deterministic/low-variance decoding (`temperature=0` if supported), fixed maximum output length, no tools/web access, no retrieval, fixed chat template, and no post-answer conversational feedback. Temperature zero is not a guarantee of identical results across all runtimes/hardware. Record the actual configuration. Ask models one request at a time or use a documented randomized order; do not feed the answer key or previous model outputs into prompts. Randomize within a reproducible seed and interleave conditions/models if technically practical, so that a run-order effect does not align entirely with one condition.

The proposed 240 calls provide a single sample per model/item/condition. That is enough for exploratory paired performance and confidence analyses but does not estimate stochastic repeatability. If compute permits later, a predeclared second-generation repeat on a subset can be a separate follow-up, not an after-the-fact addition to the primary analysis.

### 5.4 Scoring and confidence data

**Correctness rubric (primary):** score only the final answer against the answer key. For conceptual responses, define accepted equivalents and necessary qualifiers before model runs. For numeric answers, parse value and unit, apply a stated item-specific tolerance (e.g. a fixed relative/absolute tolerance chosen from the question’s rounding convention), and accept equivalent units. Do not choose a tolerance after viewing model outputs.

Record secondary rubric fields separately: reasoning materially sound/unsound/unclear; final-answer extraction status; unit status; and whether the model abstained or failed to provide a final answer. Do not let a correct explanation rescue an incorrect final answer in the primary metric. Keep the primary result interpretable and avoid assigning a subjective quality score to every chain of reasoning.

Blind the scorer to model identity and condition where feasible. A second independent scorer can review ambiguous cases; if unavailable, document that one researcher scored all outputs and report the number and resolution of ambiguous cases. Store raw text unchanged, plus extracted answer/confidence and adjudication. Never replace raw responses with only parsed data.

**Confidence parse:** accept an explicit integer/percentage from 0 to 100, convert (p) to (p/100). If no valid estimate or multiple inconsistent values are given, code it as missing/invalid; do not infer it from wording. Report valid-confidence coverage. Do not silently discard invalid confidence responses from accuracy analyses.

### 5.5 Data management and reproducibility

Freeze a versioned item file, answer key, transformations, scoring rules, prompt and analysis plan before final model calls. A dated Git commit/tag is adequate for a portfolio. Record model name, official model card/license, exact quantization file, SHA-256 where practical, runtime version, operating system, prompt hash, decoding settings, run timestamp and random seed. Save raw output with stable IDs. Keep a failure log; no silent reruns. If a technical failure requires rerun, preserve initial record and apply one documented retry rule consistently.

Do not upload private academic records, dissertation raw data, school names, participant identifiers, or unpublished student records to models or public repositories. This project’s question set should contain no personal data. The undergraduate dissertation may have ethics/data conditions that are separate from this study.

## 6. Beginner-friendly statistical analysis plan

### 6.1 What the numbers mean

- **Accuracy:** number of correctly answered items divided by number of valid scored items. Report each model × condition separately, with numerator/denominator (for example, 29/40) and a 95% Wilson interval. The interval is wide with 40 items; show that uncertainty rather than presenting a percentage as precise.
- **Mean reported confidence:** average normalized stated probability among valid confidence records. Report the confidence-valid denominator too.
- **Signed confidence gap:** mean stated probability minus observed accuracy on the same scored set. A positive gap means the model’s average reported confidence exceeds its observed fraction correct; this is a simple summary, not a full calibration diagnosis.
- **Brier score:** average of ((p_i-y_i)^2), where (p_i) is reported probability (0–1), (y_i=1) for a correct answer and (0) otherwise. Lower is better. It rewards probabilities that are closer to outcomes and penalizes confident errors. It is a proper score but is influenced by calibration and the ability to separate easier from harder items; do not call it a pure calibration-only measure.
- **Calibration plot:** group stated probabilities into a few predeclared broad bins, then plot average confidence against observed fraction correct with counts. With only about 40 records per cell, bins will be sparse; treat this as descriptive, not a stable calibration curve.
- **Expected Calibration Error (ECE):** optional only. ECE averages the gap between confidence and accuracy in bins, and its value changes with binning, especially on small samples. If reported, state the bin boundaries and provide counts; never make ECE the sole result.

### 6.2 Paired comparisons and dependence

For a given model, A vs B uses the same 40 base items. A simple beginner-appropriate primary paired summary is:

1. make one row per base item with correctness in both conditions;
2. count items that changed from correct to incorrect and incorrect to correct;
3. report the paired accuracy difference in percentage points and a paired 95% confidence interval;
4. use an **exact McNemar test** only as a secondary exploratory test of the discordant pairs, if the number of pairs supports it.

Repeat separately for A vs C. These are four main paired contrasts (two conditions × two models); if reporting p-values, control multiple comparisons with Holm adjustment and label them exploratory. Given the small sample, emphasize effect sizes, uncertainty and per-item transitions rather than “significant/not significant.”

To compare the two models for a fixed condition, their answers are also paired by item; use the same paired-difference presentation. Do not use independent-sample tests as if the models saw different questions.

For intervals on condition differences, use a **paired item bootstrap**: resample the 40 base item IDs with replacement, and each time keep all three versions of that item together. Recompute the paired difference for many resamples (for example, 2,000); report a percentile interval and disclose that with 40 clusters this is approximate. This respects the dependency of variants from one base question. If bootstrap coding is beyond the learning window, report raw paired transitions and avoid pretending that 120 variants are 120 independent questions.

Do not treat each of the 240 responses as independent. Do not claim high statistical power. Do not fit a complex mixed-effects or calibration-slope model for 40 item clusters. Avoid topic-specific significance tests; eight per topic is too few.

### 6.3 Missing and invalid data rules

- **Model refusal/no final answer:** score incorrect for the primary answer-accuracy outcome if the item was presented successfully; separately label refusal/abstention. A transparent system that abstains may be safer in some settings, so also report the rate.
- **Malformed output but a clear final answer:** score answer normally; mark format failure separately.
- **No extractable answer / truncated technical output:** code as unscorable technical failure only if a recorded infrastructure issue prevented generation. Preserve raw logs and apply the same documented retry rule to all cells.
- **Missing or invalid confidence:** retain the answer for accuracy, exclude only from confidence metrics, report count/percentage and reasons.
- **Ambiguous answer key or question discovered after outputs:** preserve the original record; do not silently remove. Record a protocol deviation and a sensitivity analysis including/excluding that item if appropriate. Best practice is to resolve ambiguity before runs.

## 7. Model access, costs, licensing and feasibility

### 7.1 Preferred zero-API-cost route: local inference

The current Ollama library lists **Qwen3 4B** at about 2.5 GB in one quantized distribution and **OLMo 3 7B Instruct Q4_K_M** at about 4.5 GB. These are model-file sizes, not total memory requirements: runtime, context/KV cache and operating system also consume memory. Qwen3-4B’s official Hugging Face model card lists Apache-2.0; AI2 documents OLMo 3 under Apache 2.0. Check the exact downloaded artifacts and terms before use. Sources: [Ollama Qwen3 library](https://ollama.com/library/qwen3), [Qwen3-4B official model card](https://huggingface.co/Qwen/Qwen3-4B), [OLMo 3 model selection and license](https://docs.allenai.org/quick_start/model_selection), [Ollama OLMo 3 tags/sizes](https://ollama.com/library/olmo-3/tags), [Ollama Windows download](https://ollama.com/download/windows).

Benefits: no per-token charge, offline/private inference after download, version pinning, and a reproducible local artifact. Costs/limits: downloads consume several GB, the computer must have sufficient RAM/VRAM, CPU-only inference may be slow, quantization can change outputs, and a local model’s answer quality may be much lower than frontier APIs. There is no guarantee either model will run acceptably on the applicant’s current computer. **Before writing the full experiment code, check RAM, free disk space and GPU/CPU; run one public practice prompt manually in each model.** If hardware is inadequate, reduce to one local model for the primary exploratory question or ask an adult supervisor to independently operate a permitted service. Do not make a two-model comparison an absolute requirement if hardware blocks it.

The chosen pair offers model-family diversity, but both are relatively small models and differ in size/training as well as family; any performance difference cannot be attributed to architecture or training alone. They are not a representative sample of “LLMs.” Use exact instruct variants and keep reasoning modes consistent (do not compare a thinking model with a non-thinking model without explicitly making that a factor).

### 7.2 Hosted inference: availability is not eligibility

| Service (checked 5 Dec 2026) | Public access/cost note | Age and research implications |
|---|---|---|
| Google Gemini API / AI Studio | Official docs list free tiers for some models and paid token prices; free-tier content may be used to improve Google products while paid-tier content is treated differently. Prices and model availability change. See [pricing](https://ai.google.dev/gemini-api/docs/pricing) and [API additional terms](https://ai.google.dev/gemini-api/terms). | The current API terms state users must be **18 or older**. The account must not be opened/used by the applicant directly while under 18. The free tier is not a reason to bypass this. |
| Groq Cloud | Developer API has model-specific rate limits and terms; current limits vary by model/account. | Groq’s service agreement states users must be **18 or older**: [official agreement](https://console.groq.com/docs/legal/services-agreement). |
| OpenRouter free models | Current page says `:free` endpoints are limited to 20 requests/minute and 50/day, with the higher 1,000/day cap requiring at least US$10 in purchased credits; failed requests can count. Model/provider availability and downstream terms vary. [Official limits](https://openrouter.ai/collections/free-models/). | OpenRouter requires users to be **18 or older**: [terms](https://openrouter.ai/terms). Not an applicant-operated route. |
| Hugging Face Inference Providers | Included credits (when available) and compute pricing depend on account and provider; [official billing docs](https://huggingface.co/docs/inference-providers/en/pricing). | Provider-specific terms apply; I did not verify a permission path that makes account use appropriate for this under-18 applicant. Do not rely on it unless an adult supervisor checks the current terms and operates it independently. |

**Illustrative token-cost estimate, not a recommendation to use this service:** the Google pricing page lists Gemini 3.8 Flash standard paid rates of US$0.75 per million input tokens and US$3.75 per million output tokens through 31 December 2026, changing to US$1.50 and US$7.50 from 1 January 2027; the listed free tier is $0, subject to availability and quota. If 240 requests average 500–1,500 input tokens and 200–600 generated tokens each, that is approximately 120,000–360,000 input and 48,000–144,000 output tokens. At the listed paid rates, the text-inference subtotal is about **$0.27–$0.81 through 31 December 2026**, or **$0.54–$1.62 from 1 January 2027**, before any tools, cache, taxes or retries. This arithmetic is a budget illustration only: confidence of prompt token counts, current rates and availability must be checked at run time. The applicant should not directly create/use this API while under 18; an adult supervisor would need to independently check terms, manage the account, and approve data handling. See [official Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) and [API terms](https://ai.google.dev/gemini-api/terms).

The preferred applicant-operated budget remains **$0 in API charges** for local inference, assuming a suitable computer and no new hardware purchase. Electricity, internet download and time are real costs. If local hardware is inadequate, one-model scope reduction is preferable to violating service terms or relying on an unverified free tier.

### 7.3 Reproducibility limits even with a local model

“Open weights” is not the same as full determinism or perfect reproducibility. The final report must state exact weight file and quantization, runtime/template, decoding settings, operating system, whether GPU or CPU was used, and the collection date. Model updates and quantized conversions can change outputs. Hash exact model files when feasible; preserve raw outputs and a lockfile for Python dependencies. Do not report only a moving tag such as `latest`.

## 8. Minimal research repository design

Do not build a web application. It adds work without advancing the research question. Start with a small Python package and transparent flat files:

```text
phystrust-study/
├── README.md
├── LICENSE
├── CITATION.cff
├── pyproject.toml
├── configs/
│   └── experiment.yaml
├── data/
│   ├── README.md
│   ├── questions.csv
│   ├── answer_key.csv
│   └── transformations.csv
├── prompts/
│   └── answer_and_confidence.txt
├── src/phystrust/
│   ├── schemas.py
│   ├── adapters/
│   │   ├── base.py
│   │   └── ollama_local.py
│   ├── collect.py
│   ├── parse.py
│   ├── score.py
│   ├── metrics.py
│   └── stats.py
├── notebooks/
│   ├── 01_data_quality.ipynb
│   └── 02_exploratory_results.ipynb
├── tests/
│   ├── test_parsing.py
│   ├── test_scoring.py
│   └── test_metrics.py
├── outputs/
│   ├── raw/               # ignored by Git until privacy/license checks pass
│   ├── scored/            # derived records
│   └── figures/
├── reports/
│   ├── protocol.md
│   ├── deviations.md
│   └── final_report.md
└── environment.lock
```

Prefer CSV/JSONL and Python’s standard data tools: `pandas`, `numpy`, `scipy`, `matplotlib`/`seaborn`, and `pytest`. Add `statsmodels` only if you have a clear planned use. Use notebooks for exploration and teaching, but keep scoring/metrics in importable functions that are testable and rerunnable. Preserve raw generations as JSONL (one response per record) and derive scored tables by script; never edit raw records manually.

Automated tests should cover answer parser edge cases, unit/rounding tolerance, missing confidence, invalid confidence values, Brier score, and paired resampling keeping variants together. Tests protect the analysis from coding mistakes; they do not validate the physics answers.

## 9. Python learning and implementation roadmap

This is a learning plan, not a completed codebase. Learn each part by implementing it yourself and explaining it in plain language. Use beginner-friendly, current material: [Python official tutorial](https://docs.python.org/3/tutorial/), [Kaggle Learn: Python](https://www.kaggle.com/learn/python), [Kaggle Learn: Pandas](https://www.kaggle.com/learn/pandas), and the [SciPy tutorial](https://docs.scipy.org/doc/scipy/tutorial/). Avoid jumping into deep learning frameworks; this is an evaluation project, not model training.

### Daily milestones (5–31 December 2026)

Plan for roughly 2–4 focused hours on most days, with at least one rest/catch-up block. If the schedule slips, protect protocol quality and a reproducible analysis over adding features.

| Date | Learning / research task | Small exercise or comprehension check |
|---|---|---|
| **Dec 5** | Read this report; inspect hardware (RAM, disk, GPU) and prior RC Trust strategy report. | Explain verbally why self-reported confidence is not student trust. Record machine specs without sharing private device IDs. |
| **Dec 6** | Read the 2024 physics uncertainty paper and Xiong et al. confidence paper. | Write 5 sentences: what each calls uncertainty, dataset/task, and what your study will add. |
| **Dec 7** | Review benchmark scope and licensing for candidate references; select topic syllabus and item types. | Write an inclusion/exclusion rule for an item. Identify a question that is too ambiguous and explain why. |
| **Dec 8** | Python basics: variables, strings, numbers, lists, dictionaries, loops, functions. | Write a small script that calculates speed/distance/time for three cases and prints units. Explain each variable. |
| **Dec 9** | CSV, paths, JSON, errors, virtual environments, Git basics. | Load a tiny self-made CSV of 5 practice questions and verify row counts/unique IDs. |
| **Dec 10** | NumPy/Pandas basics: reading, filtering, missing data, grouping. | Convert 0–100 confidence to 0–1; identify invalid/missing examples without silently deleting them. |
| **Dec 11** | Plotting and descriptive statistics. | Make a plot of toy accuracy and confidence; state why a correlation is not calibration. |
| **Dec 12** | Draft 10 practice items and transformations, not final items. | Re-solve independently, check dimensions and answer tolerances. Ask supervisor/teacher to spot ambiguity if available. |
| **Dec 13** | Install local runtime only if compatible; download one small model and manually test practice prompts. | Verify exact model, quantization and license; save one output and runtime details. No final question set calls. |
| **Dec 14** | Test the second candidate model/hardware. Decide whether 2 models are feasible. | Compare runtime and memory use on practice prompts. If not practical, revise scope to one model before finalizing. |
| **Dec 15** | Draft 40 base items and answer derivations. | Check topic balance, assumptions, units, numerical precision and no copied text. |
| **Dec 16** | Write paraphrase/numeric transformation rules; generate variants manually. | For every variant show why physics principle, demand and solution path are preserved; recompute answers independently. |
| **Dec 17** | Complete reference answer key and scoring rubric. | Test three boundary cases per numeric tolerance; freeze accepted conceptual equivalents. |
| **Dec 18** | Expert review/quality audit; revise items before lock. | Create a change log. Resolve ambiguities before any final model runs. |
| **Dec 19** | Freeze protocol, dataset, prompt and analysis plan in a dated Git commit. | Another person should be able to tell what is primary, secondary and exploratory from README/protocol alone. |
| **Dec 20** | Implement minimal data validation and load/save scripts. | Assert 40 unique IDs, 3 conditions each, answer key completeness, no empty fields. |
| **Dec 21** | Implement one local model adapter and logging on practice items only. | Demonstrate a failed request is logged and not silently omitted. |
| **Dec 22** | Implement response parsing for final answer and confidence. | Unit tests for 0%, 100%, missing, out-of-range, multiple confidence numbers, and ambiguous parse. |
| **Dec 23** | Implement correctness scoring and Brier score. | Hand-compute four toy Brier examples and match the script. |
| **Dec 24** | Implement accuracy, Wilson intervals, paired transition tables. | Explain denominator and interval in plain language. Do not run final model calls today if protocol changes are still possible. |
| **Dec 25** | Rest/light reading. Review missing-data and ethics/privacy rules. | No participant data or confidential academic files in repository. |
| **Dec 26** | Implement paired item bootstrap and a basic plot, or defer bootstrap if still opaque. | Ensure resampling draws item IDs and keeps all variants together. If uncertain, ask supervisor to review; do not use independent response resampling. |
| **Dec 27** | Full dry run on 2–3 separate practice items, check runtime/prompt/output. | Verify exact configuration, storage, no unintended web/tool use, and test invalid outputs. Then lock code/config. |
| **Dec 28** | Run predeclared primary collection only if hardware and protocol gates pass. | Log every attempted request, timestamp, model hash/config and failure. No prompt tuning after viewing outcomes. |
| **Dec 29** | Complete collection with documented retry policy; score blind to model/condition where practical. | Review all ambiguous/manual score cases and record reasons. |
| **Dec 30** | Run analysis scripts and produce tables/plots; write limitations first. | Independently reproduce one accuracy, one paired transition and one Brier value by hand. |
| **Dec 31** | Write a concise report and clean repository; tag version; final privacy/license review. | Explain design, metrics, uncertainty and one major limitation without reading notes. |

**Feasibility warning:** this is an intensive 26-day plan from no current Python experience. It is achievable only if the hardware works, item construction is bounded, and the study remains small. The applicant should not present unfinished or rushed output as rigorous research. If the schedule becomes unrealistic, submit a well-documented protocol plus a small verified pilot (clearly labeled pilot) rather than claiming completion.

## 10. Direct connection to RC Trust

The earlier report ranked the following relevant groups; exact group interests and current research are documented there and on the [RC Trust group directory](https://rc-trust.ai/research/groups). The project can demonstrate methods that transfer to their work, but it does not itself recreate their research.

| RC Trust connection | Specific transfer | Fit statement and boundary |
|---|---|---|
| **Computational Statistics with Applications in Psychology** (Marjolein Fokkema) | Data cleaning, reproducible analysis, uncertainty intervals, paired observations, transparent statistical code. Fokkema’s group works on interpretable/uncertainty-aware methods, psychometrics and education applications, and develops R software such as `glmertree` and `pre` ([official group page](https://rc-trust.ai/groups/computational-statistics-with-applications-in-psychology), [researcher page](https://rc-trust.ai/about/scientists/marjolein-fokkema)). | **Direct methodological alignment** with statistical evaluation and uncertainty reporting. The project is not psychological measurement unless human data are added (they are not). |
| **Human Factors in AI Systems** (Magdalena Wischnewski) | Trust calibration, assessment/auditing, trust labels, human-facing AI; group launched in 2026 ([official group activity](https://rc-trust.ai/news/news-detail/understanding-ai-through-the-human-factor)). Relevant work: *Certified AI System = Trustworthy?* (CHI 2026; DOI [10.1145/3772318.3791274](https://doi.org/10.1145/3772318.3791274)); *Certified But Imperfect* (CHI 2026; [CHI program](https://www.mollyn.org/chi)); and *Development and Validation of the Trust in AI Scale (TAIS)* (2026; [publisher DOI](https://doi.org/10.1080/29974100.2026.2715475)). | **Thematic alignment** with trustworthy human-facing AI. These studies measure people’s perceptions/needs or validate a human-trust scale; our project measures model outputs only. No human trust, user study, or UI experiment is measured. |
| **Psychological Aspects of Human-Algorithm-Interaction** (Greta Ontrup) | Human-AI collaboration and perceptions in work/education. Relevant activity: *Campus AI vs. Commercial AI: Comparing How Students and Employees Perceive their University’s LLM Chatbot vs. ChatGPT* (CHI 2026, [DOI 10.1145/3772318.3790622](https://doi.org/10.1145/3772318.3790622); [official RC Trust publication catalogue](https://rc-trust.ai/research/publications)). | **Broader thematic alignment only.** That paper studies people’s perceptions and usage; our project has no human-participant data and cannot establish effects on people. |
| **Human Understanding of Algorithms and Machines** (Nils Köbis) | Human and machine behavior, strategic reasoning, understanding and interaction with AI. | **Broader thematic alignment.** Model output reliability relates to the system side of human-machine use, but no decision-making or human-understanding outcome is tested. |
| **Mathematical Statistics and Applications in Industry** (Markus Pauly) | Paired design, dependence, uncertainty estimation and careful interpretation of small samples. Relevant recent work: Föge & Pauly, *Confidence Intervals for Random Forest Permutation Importance with Missing Data* (2026, [publisher DOI](https://doi.org/10.1007/s00180-026-01722-w)); it uses simulation and real-data benchmarking to study interval coverage under missingness. | **Direct methods transfer**, but physics education is not a substitute for the group’s applied-statistics research. The paper addresses feature-importance intervals, not LLM calibration. |

These specific publications show why wording matters in the application: HFAI’s 2026 studies are about **human trust, reliance, perceptions and measurement**; the proposed project instead estimates **model-reported confidence against correctness**. The shared concept is calibrated dependability, while the empirical outcome and method differ. Fokkema/Pauly work is methodologically closer in transparent statistical inference, though the application domain differs. Ontrup’s campus-AI paper is relevant to educational context but contains human perception outcomes absent from this project.

The intended evidence of transferable research competence is concrete: question specification, data provenance, scorer design, handling repeated measures, transparent metrics, reproducibility and sober limitations. Do not imply that RC Trust has endorsed this project or that the groups are recruiting for this exact topic.

## 11. Final risks and protocol decision gates

### Proceed only if these gates pass

1. **Hardware gate:** local models install and return usable short responses on practice questions; RAM/disk and runtime are acceptable.
2. **Content gate:** every final item has a checked derivation, answer, unit/tolerance and unambiguous conditions; transformations preserve intended semantics/solution structure.
3. **Scoring gate:** primary final-answer rubric can be applied without consulting an LLM judge or changing rules after seeing outputs.
4. **Protocol gate:** questions, prompt, model versions, decoding settings, exclusions, metrics and comparison plan are frozen before final collection.
5. **Learning gate:** the applicant can personally explain code that parses, scores, calculates Brier score, and forms paired item summaries. If not, narrow the code rather than submitting opaque AI-generated scripts.
6. **Ethics/data gate:** no student participants, confidential dissertation records, or identifiable data are included. Obtain supervisor guidance on whether a public dataset or expert validation requires any local review.

### Threats to validity to report

- Forty authored items are a narrow convenience sample; the applicant’s expertise improves content validity but does not make it representative.
- One prompt and one sample per cell cannot establish prompt invariance or stochastic repeatability.
- Self-reported confidence may be a language response rather than an internal probability; its calibration depends on the exact wording.
- Local quantized models are not frontier APIs; outputs depend on weight, quantization, runtime and hardware.
- The two models differ in size, data and training, so model differences are not causal evidence about any one design choice.
- Manual answer scoring can be subjective; blinding and a written rubric help but do not eliminate it.
- A numerical isomorph may accidentally change difficulty or introduce arithmetic artifacts; transformation validation is essential.
- Dataset leakage is possible even for original questions that resemble common textbook patterns. Do not claim contamination-free questions; use original wording and document sources.
- Calibration bins and subgroup analyses are unstable at this sample size; emphasize raw counts, intervals and paired transitions.
- No human study means no conclusions about trust, trust calibration in users, learning gains, classroom safety or student behavior.
- A 2027 application may require work before the project is complete. The protocol and a small verified pilot can serve as evidence of process, but should not be represented as completed findings.

### Final recommendation

**Proceed with a substantially revised project.** The broad concept is scientifically relevant, affordable in principle and closely connected to the applicant’s physics education/statistics background. It is not a novel topic in itself: physics uncertainty evaluation and verbalised confidence are already researched. A credible contribution is possible only by making the precise paired transformation design, original item validation, answer scoring and item-level dependence the center of the work. Limit the study to two named local models, 40 base items and three conditions; label it exploratory; report confidence as model-stated, not human trust; and stop if the hardware or learning gates fail.

If local inference is not practical, the strongest fallback is to **replace the two-model comparison with a one-model, carefully validated study** or submit a reproducible protocol with an explicitly small pilot. A technically larger but poorly understood or non-reproducible experiment would weaken the application.

## Key references

### Physics and science reasoning

- Reganova, S. & Steinbach, M. (2024). *Testing Uncertainty of Large Language Models for Physics Knowledge and Reasoning*. NeurIPS Machine Learning for Physical Sciences Workshop. [PDF](https://ml4physicalsciences.github.io/2024/files/NeurIPS_ML4PS_2024_225.pdf) · [arXiv](https://arxiv.org/abs/2411.14465)
- Wang, Z. et al. (2024). *SciBench: Evaluating College-Level Scientific Problem-Solving Abilities of Large Language Models*. ICML. [PMLR](https://proceedings.mlr.press/v235/wang24z.html)
- Xu, Y. et al. (2025). *UGPhysics*. ICML. [PMLR](https://proceedings.mlr.press/v267/xu25ai.html) · [GitHub](https://github.com/YangLabHKUST/UGPhysics)
- Zheng, S. et al. (2025). *Scaling Physical Reasoning with the PHYSICS Dataset*. NeurIPS Datasets and Benchmarks. [NeurIPS](https://papers.neurips.cc/paper_files/paper/2025/hash/eb5b1b97cd9568cff7b1736c01168fb7-Abstract-Datasets_and_Benchmarks_Track.html) · [GitHub](https://github.com/Zhengsh123/PHYSICS)
- Qiu, Z. et al. (2025). *PHYBench: Holistic Evaluation of Physical Perception and Reasoning in Large Language Models*. NeurIPS. [NeurIPS](https://papers.nips.cc/paper_files/paper/2025/hash/01e793f8cf5689aa0ea46a1b01071bea-Abstract-Datasets_and_Benchmarks_Track.html)
- Zhang, L. et al. (2025). *PhysReason: A Comprehensive Benchmark towards Physics-Based Reasoning*. ACL. [ACL Anthology](https://aclanthology.org/2025.acl-long.811/)
- Siddique, S. et al. (2025). *PhysicsEval*. Findings of IJCNLP. [ACL Anthology](https://aclanthology.org/2025.findings-ijcnlp.43/)
- Bralin, L. & Rebello, N. (2025). *AI Reasoning Models for Problem Solving in Physics*. [arXiv](https://arxiv.org/abs/2508.20941)
- Çörekci, E. & Çörekci, G. (2026). *Evaluating LLMs on school-level Turkish university entrance physics exams*. *Physics Education*. [IOP](https://iopscience.iop.org/article/10.1088/1361-6552/ae9bf4)
- Geisler, S. & Kortemeyer, G. (2026). *When AI evaluates its own work*. *Physical Review Physics Education Research*. [APS](https://journals.aps.org/prper/abstract/10.1103/9hh9-vt4d)

### Confidence, prompt sensitivity and abstention

- Xiong, M. et al. (2024). *Can LLMs Express Their Uncertainty? An Empirical Evaluation of Confidence Elicitation in LLMs*. ICLR. [Paper](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6733cf15e10e2cd1d59af033c3bb8507-Abstract-Conference.html)
- Groot, T. & Valdenegro-Toro, M. (2024). *Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models*. TrustNLP. [ACL Anthology](https://aclanthology.org/2024.trustnlp-1.13/)
- Sclar, M. et al. (2024). *Quantifying Language Models’ Sensitivity to Spurious Features in Prompt Design*. ICLR. [Conference page](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6c0e99d736da621403018ca7b32b1a4d-Abstract-Conference.html)
- Liu, Y. et al. (2025). *MetaFaith: Faithful Natural Language Uncertainty Expression in LLMs*. EMNLP. [ACL Anthology](https://aclanthology.org/2025.emnlp-main.1505/)
- *Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs* (2025). EMNLP. [ACL Anthology PDF](https://aclanthology.org/2025.emnlp-main.1006/)
- *ConfidenceBench: Evaluating Confidence Calibration in Large Language Models* (2026 preprint). [arXiv](https://arxiv.org/abs/2607.20526)
- Wen, L. et al. (2024). *Know Your Limits: A Survey of Abstention in Large Language Models*. [arXiv](https://arxiv.org/abs/2407.18418)

### Local models and provider terms

- Qwen Team. *Qwen3 Technical Report*. [arXiv:2505.09388](https://arxiv.org/abs/2505.09388); [Qwen3-4B model card/license](https://huggingface.co/Qwen/Qwen3-4B)
- AI2. *OLMo 3 model selection and license*. [Official documentation](https://docs.allenai.org/quick_start/model_selection); [Ollama quantized tags](https://ollama.com/library/olmo-3/tags)
- Google. [Gemini API terms](https://ai.google.dev/gemini-api/terms) · [Pricing](https://ai.google.dev/gemini-api/docs/pricing)
- Groq. [Services Agreement](https://console.groq.com/docs/legal/services-agreement)
- OpenRouter. [Terms](https://openrouter.ai/terms) · [Free model limits](https://openrouter.ai/collections/free-models/)
- Hugging Face. [Inference Provider pricing](https://huggingface.co/docs/inference-providers/en/pricing)
- OpenStax. *College Physics 2e license information*. [Preface](https://openstax.org/books/college-physics-2e/pages/preface)

## Outstanding information before protocol lock

1. What are the computer’s RAM, free disk space, and GPU/VRAM (if any)?
2. Can a physics lecturer or supervisor review the 40 items and answer key before collection?
3. Which introductory syllabus should define the population of questions (e.g. first-year university mechanics/electricity/waves, or senior-secondary physics)?
4. Can the applicant commit enough time for the intensive December schedule, or should this be reduced to a protocol plus pilot?
5. Does an RC Trust contact or prospective supervisor recommend a particular domain/model or require a specific method? This should not be assumed from public group interests.

