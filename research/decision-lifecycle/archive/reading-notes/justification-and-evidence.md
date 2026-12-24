# 阅读速记：条款怎样才算成立

2026-12-23 阅读证据合并、法律证明、安全论证和缺失数据等文献时的速记，以英文为主。标题后面的 READ 写明读了哪几节。

**整理后的版本：** [《证成该怎么算：最弱事实、累积证据、先查全再谈强弱》](../clause-evidence-research/literature/justification.md)。通用大模型的名称换成了编号（M01 到 M08，同一个编号是同一个模型），要查名称请看原论文。

下面是当时的记录，没有改写。

---

# notes (justify worker)
## 2604.21851v3 Arnold, Choe, Scarsini, Tsetlin "Betting on Bets" (1 Aug 2026) read: abstract, intro, Sec 6, Supp C.2, C.3 start
- C.2: "It is routine to check that, for H0'(zi)-e-variables Ei, the minimum min Ei is an e-variable for H0'. mimics max p for IUT. Although statistically valid, the minimum approach can be very conservative in practice, as it is often possible to design more powerful e-variables by incorporating dependencies"
- Prop 3: finite support, paired iid (X_t,Y_t): (a) min of e-processes is e-process for union null (any stopping time; proof E[min]<=min E<=1) (b) -> infinity under every eps-separated alternative (c) asymptotically log-optimal up to eps: no other e-process for the union null grows faster
- Cor 1 / Zhang et al 2024 Thm 6.2: union null not convex -> no e-variable nontrivial for ALL alternatives simultaneously
## Berger 1980 FSU report M555 (= Technometrics 1982 precursor), OCR at archive.org/details/DTIC_ADA091607. READ sections 1-3,5
- Thm1: if each psi_i is level-alpha test of Theta_i (ALL theta in Theta_i, incl. any value of other params) then "reject iff all reject" is level alpha for union. No independence. 
- Thm2: size exactly alpha: power of psi_i depends only on theta_i, =alpha at boundary, others ->1. "maximum of consumer's risk occurs when one parameter just fails and all other parameters are very good"
- Thm3 (Lehmann 1952 Thm 4.2): UMP among nonrandomized tests w/ monotone rejection regions, given joint distribution stochastically increasing in theta.
## Nichols et al 2005 NeuroImage 25:653 READ all main + App A
- global null (AND of nulls) vs conjunction null (OR of nulls). min-stat vs global null invalid: size alpha^(1/K). K=2: 0.2236 at nominal 0.05 (table 1). MS/CN: all individually significant; valid under any dependence. false pos rate varies 0.0025..0.05.
- misuse survey: of 25 abstracts across tasks 19 incorrect, 5 unclear, 1 correct
- drug parable t=.5,1.1,1.3
## Friston Penny Glaser 2005 READ all: agree "valid", "very conservative"; alternative k>u effects (partial conjunction) - only legit if inferential target weaker.
## Perlman & Wu 1999 Stat Sci 14:355 READ sec 1-4, 6, 7 (stat.ubc.ca/~lang/Stat300/PW99.pdf)
- problem (6) H0: mu1<=0 or mu2<=0 (bivariate normal, identity cov): LRT = min(X1+,X2+)>=z_alpha i.e. weakest-link rule; bias: power at (0,0) alpha^p.
- Berger 1989, Liu&Berger 1995 tests: size alpha, everywhere more powerful. P&W: reject at points arbitrarily near origin/ even with all sample means negative -> "clearly inappropriate"; "if unsatisfactory, the solution is very simple: more observations are needed, not Better New Tests"
## 2511.04130 Dey, Banerjee, Bhuyan, Majumdar (2025) READ sec 1-2.3, start 3
- PCH e-value for "fewer than r of n true": average of the n-r+1 SMALLEST e-values; 2<=r<=n so r=n gives min. Lemma 2: valid (FDR) under arbitrary dependence. "tight only for the least favorable null" (r-1 non-null).
## Vovk & Wang 2021 (1912.06116) READ sec 3,4. Prop 3.1 mean essentially dominates any symmetric e-merging fn; Thm 3.2; Prop 4.2 product weakly dominates for independent; sequential e-values: E[E_k|past]<=1 -> product valid.
## Wang 2025 (2409.19888) READ sec 1-3: Thm 1: e-merging fn admissible iff weighted average with constant 1.
## Ramdas & Wang book 2410.23614v6 READ sec 3.2, 6.2, 7.8, 8.1-8.3. Prop 6.6: finite null {P1..PK}: numeraire = dQ/dP*, P* = KL-projection on conv hull. Thm 8.12 any se-merging dominated by martingale merging fn prod(1-l_k+l_k e_k), l_k predictable. 
## OWN: min(Q/P1,Q/P2)=Q/max(P1,P2) <= Q/(lP1+(1-l)P2): numeraire dominates min for simple component nulls; gap <= 1/min lambda* (<= m if equal weights) -> const factor, no growth-rate loss.
## OWN: AND -> min, OR (several mechanisms) -> weighted average; both valid under any dependence.
## Graydon & Holloway NASA TM-2016-219195 READ 4.3.2-4.4.2, 5, 8, App A
- 12 techniques reviewed; counterexamples for 9; for 6 of 12 "evidence for one claim is allowed to mask missing evidence or counterevidence for the same or different claims". DS example: 21 hazards, one with suff .05 insuff .90 -> top claim suff .765 (vs .801) still "acceptable"; counterevidence .777. Equal-weight average. Splitting hazards arbitrarily flips result (.765 vs .079)
- "no plausible justification for relying on one of these techniques in making decisions about which critical systems to deploy"; 5.2 fallacy of overprecision; experiment by Cyra&Gorski: RMS inconsistency .62-1.03 category
## Bloomfield & Rushby 2604.00034 (Mar 2026) READ sec 1,2,3.1-3.3, 5,6,7
- old: product; sum of doubts: doubt(parent)<=min(1,sum doubt) = Frechet lower bound. Table1 conf .9,.85,.8 -> .55 sum of doubts; product .612; mean .85; product of doubts .997
- probability only after logical soundness; "one subclaim low -> would not have been adjudged true in logical assessment"; "numbers supplementary: compare arguments, allocate effort"
- DST "attempting to perform three different assessments simultaneously: logical soundness, dialectical examination, evaluation of strength"
## KEY OWN POINT: min is valid for tests/e-values(error control under union null) but for POSTERIOR probabilities min is the UPPER bound: P(A&B)<=min; guaranteed lower bound is 1-sum of doubts.
## Bloomfield, Netkachova & Rushby 2405.15800 (May 2024) "Defeaters and Eliminative Argumentation in Assurance 2.0" READ sec 2.1-2.6
- three-valued logic: true/false/unsupported. Summary of propagation rules 2.4: evidence confirmation measure strongly positive->true, neutral->unsupported, strongly negative->false; general block all subclaims true->parent true otherwise UNSUPPORTED (not false: "denying the antecedent"); false propagates only when subclaims equivalent to parent or via exact defeater; doubt w/o subcase makes claim unsupported.
- ASP/s(CASP) translation: strict neg vs NAF.
## Bloomfield & Rushby 2409.10665v2 READ sec 3,4: product and sum-of-doubts; "excising any subtree will increase probabilistic confidence at top" -> only do numbers on sound cases; "absolute values of the probabilities propagated carry little significance"
## de Cooman & Zaffalon 2004 cs/0305044v2 (AIJ) READ intro, sec 4 Thm 5 + discussion MDI/MAR
- medical test missing example: posterior vacuous [0,1] if mechanism unknown; naive .99
- Thm5 CUR: R(f|e,*) = min_r P0(f|e,r); assumptions: MDI (given full attributes, missingness irrelevant to class), P0>0, nothing known on mechanism. decision: c' > c'' iff preferred under ALL completions; else "partially determinate".
- limits: if always missing -> MAR -> CUR too weak. If absence itself is predictive -> make it an attribute. MAR/MDI not testable from data.
## Zaffalon & Miranda JAIR 2009 1401.3471 READ sec 1, 3.2-4.1: CIR generalises: coarsened obs, mix CAR + unknown; result = min over completions with positive upper prob.
## Halpern & Pucella "Evidence with uncertain likelihoods" (UAI 2005; journal ver) READ sec 1-5 (www.cs.cornell.edu/home/halpern/papers/uncevidence.pdf)
- weight of evidence w(ob,h)=mu_h(ob)/sum mu_h'(ob): function prior->posterior; Dempster's rule = product, assumes independent observations; Prop 2.2 (H&F 1992 Thm)
- unknown likelihood: set Delta of likelihood mappings -> set of posteriors, lower/upper. Correlated Delta (same sensor for all readings, "factory 1/2") cannot be handled by refining hypotheses (Prop 3.3). Sec 4: combining depends on whether SAME likelihood fn applies for each observation -> {w_i ⊕ w_i} vs {w_i ⊕ w_j}
## 2609.12156 Hoelter et al. (Sep 2026) decision-basis contract medical billing READ secs 1-6 full
- 2 layers: deterministic rules + LLM per item (support/contradiction/missing attr); verbatim-evidence gate; fail closed; precedence NOT_SUPPORTED > NOT_EVALUABLE > INSUFFICIENT > SUPPORTED; SUPPORTED only if every item supported and rules pass (=conjunction, weakest link)
- 36 synthetic cases (79 items), 4 local models, 1 run. correct/36 system vs ablation vs baseline: M01 28/31/35; M02 22/20/19; M03 33/31/32; M04 28/32/32. False acceptances: 0/2/0; 5/10/14; 0/3/2; 1/1/0.
- evidence gate downgraded 21 item verdicts, 19 of them were correct before the gate. Literal presence not semantic relevance.
## 2508.21051v3 Jurayj, Holzenberger, Van Durme (AAAI 2026) READ all main text
- SARA: 100 tax cases (synthetic), LLM -> Prolog facts; SWI-Prolog executes; refuse if program fails or if 2 samples disagree. cost = refusal \$270, overstatement amount, 20% penalty if substantial understatement.
- With GOLD statutes + retrieved exemplars: M05 few-shot 86/9/5 cost \$15.78±10.34 (prose says "deferring unless two agree" is the best but table shows few-shot single = 15.78, few-shot x2 = 84/6/10 \$29.28 -> inconsistency in paper text vs table); M06 few-shot 87/8/5 \$247.99±341.76 -> x2 81/5/14 \$40.08±15.87; Direct+Few-shot 47/0/53 \$143.10
- WITHOUT gold statutes: best M07 parsed 75/15/10 \$47.43; M05 direct 76/24/0 \$299; direct+direct 73/9/18 \$122.72
- so error rate among answered never below about 5-10% with coverage >80%; double-sampling removes ~1/3 to 60% of errors
## Denoeux 2008 AIJ (author version Oct 2007) READ secs 1, 2.1 part, 3 (props), 6, 7
- "The other, and perhaps more fundamental, limitation of Dempster's rule lies in the assumption that the items of evidence combined be distinct or, in other words, that the information sources be independent" ... "no elementary item of evidence should be counted twice".
- cautious rule = min of conjunctive weights (idempotent, assoc, comm; no distinctness assumption; needs all sources reliable). Bold rule for >=1 reliable.
- sim K=2, d=10 features equicorr rho 0/.5/.9: Dempster/TBM better at rho=0, cautious better at rho>0.
## 2404.17977v2 Pandey et al. 2024 prior authorisation multi-agent READ secs 1-7
- leaf item True/False/No Information (Kleene): AND: T&NI=NI, F&NI=F; OR: T|NI=T, F|NI=NI. conf: AND True -> min of child conf, AND False -> max of False child conf; OR True -> max. (Fig 9,10) low root confidence -> human review.
- data: MIMIC discharge summaries, 281 checklists, 4577 leaves, 3 annotators majority. M08 leaf acc 86.2% (3-class); evidence recall .67 at k=20.
- "95.6% overall checklist judgement" is only propagation accuracy on 4500 SYNTHETIC sub-checklists with randomly assigned leaf labels (LLM doing AND/OR!) -> not an end-to-end case accuracy. No false-approval rate, no coverage curve reported.
## 2307.15051 TrialGPT (Jin et al., Nat Commun 2024; arXiv version) READ results + methods
- 4-valued criterion labels: inclusion {included, not included, not enough information, not applicable}; exclusion {excluded, not excluded, NEI, NA}. 1,015 patient-criterion pairs, 3 physicians: M08 acc .873 (experts .887-.900); inclusion .899; exclusion .859, "excluded" 1.00, NA .98; confuses not excluded / no info / not applicable. Errors 26: 30.7% wrong reasoning (NEI where implicit), 26.9% ambiguous label definition NEI vs NA.
- trial-level aggregation: % included (additive) NDCG@10 .6097, AUROC excluding .6765; % not included .6652; % excluded .6477; LLM eligibility score .7252/.7895; combination .7275/.7979. -> scores rank; not verdicts; criterion acc .87 does not give reliable trial verdict
## 2511.09008v2 ARc = Automated Reasoning checks (AWS) READ secs 1-5 main text
- deployed commercial guardrail. NL policy -> SMT rules (offline, vetting), NL claim -> (P,C) by k=3 LLMs, equivalence check; confidence threshold 3/3 else TranslationAmbiguous. Findings: Valid / Invalid / Satisfiable (neither entailed) / Impossible / NoTranslations / TooComplex / TranslationAmbiguous.
- soundness := 1 - FP/#all samples. 563 instances x3 = 1689 decisions. ARc 3/3: S 99.4, FPR 1.8, precision 94.4, recall 14.9, TP169 FP10 TN548 FN962. 2/3: 99.2, prec 93.2, rec 16.9 (TP191 FP14). no redundancy: 98.4, FPR 4.8, prec 92.2, rec 28.0 (317/27). LLM judge x3 3/3: 98.2; prec 92.4; rec 32.4. LINC 99.9; prec 98.7; rec 6.6 (75/1; 696 errors).
- their choice of "soundness" = prior rate, not posterior precision. MY NOTE: under +1/-20 need precision >= 20/21=95.24%: ARc 3/3: 169-200 = -31 -> loses; LINC 75-20=+55.
- case study vetting: soundness 96.8->100, recall 25->45.5 (App A.1). Limit: mutated examples.
## Joyce 2005 "How Probabilities Reflect Evidence" (Phil. Perspectives 19) READ secs 1 intro, 3, 4 part, 5, 6, 7 start (joelvelasco.net pdf)
- 3 dims: balance (credence value), weight (gross amount; resilience), specificity (spread over credal set; interval).
- Example: 4 urns; Jacob 5/5 blue -> P(next blue)=.959; Emily 17/20 -> .666626; after 5 more green: Jacob -> .5, Emily .666016.
- "No satisfactory measure of the weight of evidence has yet been devised." log LR (Good) does not measure Keynes weight. W(X,E) proposed only when credence mediated by chance hypotheses.
- unspecific/incomplete evidence: refrain from precise prob, use set; interval [x-, x+].
## Dezert & Smarandache math/0404371 READ sec 1-2, 4.1 (states Zadeh 1979 example): m1(M)=.99,m1(T)=.01; m2(C)=.99,m2(T)=.01 -> Dempster m(T)=1. conflict .9999. (authors promote own rule DSmT; math.GM)
## Choe & Ramdas 2402.09698v5 (JRSSB acc.) READ abstract, sec 1.1-1.3, 2.1: e-process valid only for stopping times of ITS filtration; coarser -> finer fails (mean 1.39 in example at stopping time using raw data). adjusters lift at log cost. "cautious about exactly what information is included in the stopping rule".
   -> our case: fact-k process must be valid given ALL readings used for stop/selection; ok if fact-k reading errors cond. indep of other facts' readings given truth.
## OWN CALCS (calc.py, calc2.py; exact enumeration, TPR .9 FPR .1, threshold e>=20)
- m=4 facts, 2 readings each, only fact1 false: P(rule fires) product .905, mean .993, min .0053; all true: .995/.999/.431. m=2: product .156, mean .812, min .0081. product valid for all-false (.0004).
- m=4 n=3: harmonic mean (= optimal e-value when readings indep across facts & symmetric: Q/avg P_k = HM of LR_k, between min and m*min): power .659 vs min .282, false .0112 vs .0004; it fires with one fact at LR 9 and others at 729.
- sequential reading of weakest open fact, stop at LR>=81 or <=1/81... barrier net +-2: power .952 (m=4), false M .0118, mean 9.5 readings (sim), so power loss vanishes if readings can be added.
- common mode: share c of false cases where every reading of same reader is wrong: true LR of n agreeing readings = a^n/(c+(1-c)b'^n) <= 1/c. c=.05: 1:9, 2:15.4, 3:14.5, 5:11.8 vs naive 81,729,59049. naive barrier false proof rate .053 (c=.05), .081 (c=.08).
## van der Heijden, Kopp, Kargl 2018 1805.01388 (subjective logic fusion) READ sec I, II.A, IV part
- opinion (b,u,a): u "represents the lack of evidence"; cumulative fusion = add evidence of all sources; averaging = average (for dependent sources); BCF (Dempster generalisation) "conflict is essentially discarded". Choice of operator is by assumption about dependence. -> gives a name for unknown (u) but no error guarantee.
## NOT obtained (bot challenge): Clermont 2013 (core.ac.uk 216731424), Schwartz & Sober 2017 (wmlawreview), Nance 1998 (uclawsf, case.edu). Snippet only: Clermont uses MIN operator for elements; Schwartz&Sober: each element necessary not sufficient + dependence.
