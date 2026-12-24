# 阅读速记：视觉证据

2026-12-23 阅读放大重看、瑕疵检测、同件比对等文献时的速记，以英文为主。标题后面的 READ 写明读了哪几节。

**整理后的版本：** [《视觉证据：放大图、同件比对、瑕疵检测各能带来什么》](../clause-evidence-research/literature/visual-evidence.md)。通用大模型的名称换成了编号（M01 到 M27，同一个编号是同一个模型），要查名称请看原论文。

下面是当时的记录，没有改写。

---

# notes (working)
## 2611.26904 What Does a Zoom Actually Add (Rice, Nov 2026) READ: abstract, 1, 3, 4, 5, 6, 7(limits), App I, L, Tab S10, S11
- 3 VLM 7-8B; oracle region. V*/ZoomBench/TextVQA. 2753 rescued failures
- 17x downsample: upsampling already-seen pixels fixes 47-73% of zoom-rescued; sham 1-3%
- native res Table S10: M01 ZoomBench base .380->.476 rescued 82 hurt 31; M02 ZoomBench .428->.538 resc 115 hurt 39; V* .791->.937 29/4; .843->.953 21/4; TextVQA native 21/30, 19/39 (net zero/neg)
- own boxes: 17x predicted boxes cover target centre only 19-62% ; w/ own region 33-78% of rescued failures fixed by nothing
- ZoomBench: "majority of failures are not fixable by the oracle zoom at any budget" (Fig S11)
- magnification 6-12x per side on objects; 4x for text then declines
## 2602.01334 MED (ICML 2026) READ: abstract, 1, 3 part, 4.2-4.6, 5, Tab 3, Tab 7
- Tab 3/7 avg over 6 benches: M01 no tool 48.4 / schema-only 42.6 / tool 42.2 ; M02 53.0/40.0/61.2
- tool share of RL gain 0.30 / 0.22 -> >70% intrinsic
- P(correct|call, persistent failures) little improvement
## 2611.27490 Doppeldwarf-306 (Nov 2026) READ: all main text
- 1691 photos of 306 statues; DINOv2 top1 93.1; unseen photographer 81.8 (DINOv3 85.2)
- one reference left: 60.4% ; six+ 92.2
- LoFTR rerank +3.6 [2.2,5.2]; DISK+LightGlue +2.5; SIFT +0.3 n.s.; on DINOv3 +2.0 -> 87.2
- reject unknown: FA@90 cosine 38.3 -> margin 19.6 (DINOv2); DINOv3 21.6 -> 7.7
- phone photos 51 only: -4.6..-5.2 pts
## 2510.05903 Kaputt (ICCV 2025, Amazon) READ: all main text + suppl. tables 4, 8-35
- 238,421 imgs, 48,376 items, test 10,067 (2089 minor, 1117 major). Station photos: top-down, constant LED light, random pose => NOT consumer photos; ref imgs 1-3
- Table 2 R@1%FPR: random 1.08 | M03-icl 0.31 | M04-zero .81 | CLIP 1.53 | PatchCore50 (refs) 2.18 | WinCLIP-few 1.56 | ResNet50 sup 30.01 | ViT-S (DINOv2 pretrain,1024px) sup 59.36 | AutoGluonMM 46.26 | PatchCore50-ft 2.37 | AutoGluonMM-ref 13.32 | M04-ft 3.62
- Table 27 ViT-S superficial(dirt,scratches) R@1%FPR 46.55; Table 15 M05-icl superficial .28; Table 21 PatchCore superficial 4.28
- Table 3 (1% defect in train): query only AP 57.7 AUROC 74.4 ; query+ref 40.4 / 63.2 => naive refs HURT
- "Adding reference images naively degrades rather than improves performance"
## 2605.08820v2 FraudBench (NTU+Alibaba, v2 27 Sep 2026) READ: abstract,1,3,4,5, App D.4.1-D.4.8, E, F
- real user review photos (Amazon Reviews 2023, Trip.com, GrabFood) 822 reviews; 12,868 eval imgs; 30 MLLM, 8 detector ckpts => consumer photos YES (but fakes synthetic, 12 generators)
- Tab1: MLLM avg TNR .938, avg TPR .230; Human TPR .42-.71 TNR .793 bal .686; ForgeLens[GenImage] bal .904 TNR .957 but Grok Imagine TPR .158
- Tab58 fixed FPR: ForgeLens[GenImage] AUROC .913 TPR@1% .711 @5% .840; IAPL[SD] TPR@.5=.956 but FPR .552, TPR@1% .102 ; Effort[Chameleon] AUROC .399
- D.4.8: MLLM x detector 224 pairs, median phi .031, |phi|<.1 for 193; M06 catches 174/910 missed by ForgeLens; OR-fusion only +0.010 bal acc because extra FPs
- multi-view: no review: .591 single -> .621 joint -> .700 multi-step (6 MLLM)
- D.4.7 M07 returns box of manipulated region for 289/1012 REAL damaged images; FakeShield 155/1012
- prompt variation: no single best
- file-level confound: "detector scores may partly reflect such properties"
## 2412.05826 Doppelgangers++ (CVPR 2025) READ: abstract,1,2,3.1-3.3,4.1-4.5 , Tab 1
- balanced pairs; Recall@Prec=.99 (trained DG / DG+Visym): DG test DG-OG .611/.614 ours .690/.642; Visym .340/.623 vs .542/.901; Mapillary OOD DG-OG .003/.000 vs ours .310/.736
- "All of these local feature matching methods ... lack ability to incorporate negative evidence" ; MASt3R itself conflates doppelganger pairs
- buildings/streets, not products
## 2610.29174 LocalAgent (NeurIPS 2026) READ: abstract,1-5, App A,B,C,F ; Tables 1-11
- pairs from TWIN (Amazon review photos) + ILIAS, landmarks, MET, CUB, Inquire; 12k queries, balanced-ish; accuracy only (NO FPR)
- LEV = DINO patch match (LAC) + XFeat keypoint/inlier (LGC) returned as scalars; called on 12.13% of samples
- Tab1 mean acc: M08 73.3; CoT-RFT (no tool) 75.8; LocalAgent 80.7; M09 86.1; M10 82.2
- Tab4: same model + crop tool same protocol: pair 76.81 mul 74.47 mean 75.64 vs LocalAgent 87.55/73.85/80.70 => re-feeding crops ~= no gain; different-kind evidence helps
- Tab7: matching alone w/ oracle threshold: DINO full 74.23 / localized 75.06 ; XFeat 69.23/71.11
- Tab9 (n=1000 TWIN-Eval strat.): hard cases base 72.1 CoT 76.7 LocalAgent 80.9; other cases 88.8 / 78.2 / 69.2 (!!)
- failure: localisation, blur, repetitive texture, one region covers not all
- Limit: only regions proposed by MLLM; TWIN-Eval below base
## 2512.23592 TWIN / Same or Not (CVPR 2026) READ: abstract,1,3,4, Tab main, App A.2-A.3, B.2
- 561K pairs, Amazon Reviews photos; "identical" = same/identical PRODUCT (duplicates merged), not same physical unit; eval balanced 50/50
- pair acc TWIN-Eval: M09 92.2, M10 89.1; ILIAS 95.0/92.2; M11 70.4 -> 88.9 after TWIN training. Accuracy only, no FPR
## 2309.02420 Doppelgangers READ: Tab1, 6.1, App B.3, Tab 6-7, Fig 9
- match counts: SIFT+RANSAC AP 83.4 AUC 80.2; LoFTR 85.3/78.9; SuperPoint+SuperGlue 79.6/76.8; DINO 62.0/60.9; trained classifier 95.2/93.8; at .5 353 FP(2118 TN..)
  "number (or ratio) of matches alone is insufficient"
  NOTE text says FP 353 & FN 210 but matrix labelled: row Negative 2118 / 210 ; row Positive 353/1975 -> inconsistent; do not quote
## 2410.00713v8 RAD (Oct 2026) READ: all main text, Tab 1-4
- 13 cats, 68 viewpoints, uncontrolled light, robot arm; 59 normal train views/instance; image AUROC PatchCore .833, EfficientAD .803, WinCLIP .646, M09 .517, M01 .305; can(reflective): .884? charger .601 cup1 .639
- no low-FPR numbers
## 2410.09453 MMAD (ICLR 2025) READ: 3.4, 4.1-4.4, 5, App A.1-A.4, A.7, Tab 2,3,5,6,8, Fig 6
- Tab3 0-shot->1-shot+ (retrieved closest normal ref) anomaly discrimination: M12 58.43->62.22; M13 64.30->69.23; M14 +1.32; M15 -3.45; most open models drop
- >1 ref little gain, >8 declines (M13, Fig 5)
- Fig6 (M14 base 63.84): PatchCore overlay -3.87..-12.62; AnomalyCLIP -4.21..-6.40; GT bbox +10.10; GT text +24.89 -> "overkill"
- Tab8 M09 recall 67.37 precision 75.68; human expert 94.25/98.89 (177 q only)
- CoT no improvement in anomaly discr.
- controlled industrial images (MVTec, VisA, LOCO, GoodsAD)
## 2609.22910 CounterCredit (Sep 2026) READ: abstract, 1, 2 (so far)
- on cold-start ckpt only 10-12% of visual calls both needed and used; released agents spurious 47-84% avg over V*,HR4K,HR8K (36-87 per-benchmark); test = swap real crop with random same-size patch
## 2604.24396 Active-Look (Apr 2026) READ: 1,2,4.1
- object existence POPE; zoom vs highlight regime dependent
- CounterCredit Tab 2 spurious-call rate on V*: DeepEyes 87.4, Pixel-Reasoner 68.1, Mini-o3 40.7, Thyme 36.1, own 31.4; Tab 7 every call: needed 13.9, used 15.1, both 11.8 (V*, SFT ckpt); Tab 8: real crop vs random patch changes the decoded answer in 33.3% of draws for "real" calls, 2.0% for "waste" calls
- Tab 9: SFT no call 75.4 / random 73.8 / real 75.4 (V*) -> real crop adds nothing at first call for untrained policy
## 2602.11858 ZoomBench / Zooming without Zooming (Feb 2026) READ: 5.1, 6, Tab 7, 8
- dual view: avg global 49.97 vs regional 71.14 -> gap 21.17; Structure 25.0, Material 23.4 biggest; M16 47.22->70.06; M07 59.29->78.34. Region given by annotated box (oracle). accuracy only.
- authors: zoom = "information-neutral" unless original was downsampled
## Wayfair blog: no numbers at all (WebFetch summary) -> do not cite as evidence
## 2606.16569 PROSE (2026) READ: 4.2-4.4 part, App B.4, Tab 3b, 4
- same PHYSICAL object across two captures of a room, many near-identical chairs/lamps/monitors; M17 on crop grid + context frame + double-phrased (same? / different?) verification
- Tab 4: node precision 70.4 (ADT) / 73.4 (AEA), recall 49.6 / 50.6; embedding baseline GDino+CLIP precision 14.2 / 14.6
- Tab 3b: F1 .45 full; w/o 2x verif .36; w/o cropping .34; w/o height bins .29
- App B.4: 'A bare "are these the same?" query carries a yes-bias'
## 2603.17186 nyris Visual Product Search Benchmark (Mar 2026, vendor report) READ: 1,3,7,Tab 3
- user-captured photos -> catalogue. Furniture (371 queries, 50,641 products) R@1: DINOv2 40.2, DINOv3 48.5, SigLIP2 57.4, M18 68.2, own GEM 65.8. Clips&Connectors (3,624 real queries, 12,531 fasteners) R@1: DINOv3 26.4, SigLIP2 10.6, own 63.4. Embeddings at 224 px for DINO. No threshold/FMR numbers. vendor conflict
## 2503.21622 MVTec AD 2 READ: 4.3, Tab 7,8,9,10,11, suppl B
- AU-PRO@0.05 (256px) regular/mixed light: PatchCore 28.8/26.0, EfficientAD 30.8/19.2, MSFlow 24.3/11.9; half-original resolution PatchCore 62.3/52.6
- threshold from normal data only: pixel F1 best 21.8; PatchCore 3.7
## 2502.12084 VLM2-Bench: only skimmed, do not cite numbers
## 2611.26199 FaithTwI "Learning to Think with Images Faithfully via Adaptive Data Selection" (19 Nov 2026) READ: 1, 2 (rest next)
- Tab 1, V*, first crop replaced by target-absent random crop: share claiming to SEE the target: DeepEyes 98.8, PixelReasoner 56.9, CodeV 0.7 (but CodeV denies target in 87.9% of correct crops), FaithTwI 2.2 (FNR 8.7)
- real crop setting FPR: 94.1 / 91.9 / 10.7 / 18.2
- RL training pushes FPR 51.7 -> 100 (replicated DeepEyes)
- zooming gains at most 3.0 pt for three released models, sometimes negative
## Tabernik & Skocaj, ERK 2025 (Slovenian) second-hand clothing READ: whole paper (5 p.)
- real sorting line (Wargon); 258 defect + 10,943 clean training imgs, 98 defect + 939 clean test imgs; binary damage (holes, stains, abrasions)
- best SuperSimpleNet w/ masks AP 71.7 AUC 91.6; same without mask training 57.4; ViT-B 61.6; DINOv2-B 24.9
- operating point: misses 27 of 98, false alarms 34 of 932 (~3.6%)
- caveats: best checkpoint chosen on test AP; images labelled damaged but where authors saw no damage were REMOVED ("large share"); fixed station, not consumer photos; background removed
## 2612.00589 VERVE "Verified Visual Search" (Dec 2026) READ: 1 part, 2.2, 4.2, 4.3, D.11.5-8, Tab 1,2,13,21,23,27
- Tab 13 (VERVE-BINARY, is the claimed detail there?): accuracy when truth = NO: M19 92.50 -> +DeepEyes 40.32, +DeepEyes-V2 10.25, +Thyme 68.25; M20 83.59 -> +ZwZ 50.50; M21 74.61 -> +Vision-OPD 55.12; M22 90.09. truth = YES rises to 95-99.9
- Tab 2 hallucination avg: M19 72.3 -> DeepEyes-V2 40.6; ZwZ 76.1->66.9
- Tab 1 paired acc: M22 41.5; human avg 70.5 (Tab 27; 50 pairs)
- training with balanced true/false-premise questions repairs it: M21 truth=NO 74.6 -> 95.9 (plain)
- generic scenes, not consumer products
## 2605.26380 VisualNeedle (May 2026) READ: 4.2-4.4, Tab 3
- 300 q; M23 12.00 crop-black -> 56.00 real crops; human majority 63.00
- V* with BLACK crops still 75.9-87.4 -> V* gains are no proof the crop was used
- gain vs harm: M23 129:15; M07 111:11; M24 75:20; M25 63:16; M26 26:17
- FaithTwI Tab 7: with vs without tool V*: DeepEyes 81.8/83.8, PixelReasoner 82.5/79.9, CodeV 80.6/77.7; Tab 11 human check: DeepEyes first crop contains target only 66.3%, PixelReasoner 52.4, CodeV 67.5; Tab 12: when crop misses target, DeepEyes "not noticed" 90.9%; Tab 13: DeepEyes had inferred an answer before seeing the crop 88.0%
## 2603.25450 CMP cross-model disagreement: text only (MMLU etc.), not visual -> skip
## 2611.18734 STILL "Is It Still There? Place-Registered Verification" (10 Nov 2026) READ: abstract, 1-5.5, Fig 2, Tab 1-4 (limitations next)
- control pairs where nothing changed: zero-shot VLMs flag 83-92/93% (M21 268 of 289 = 93%); SAME untrained M27 asked at the geometry-registered place: 12%; fine-tuned STILL 7% (spec 92.7)
- trained holistic FT still 70% false alarms (spec 30.2); F1 39.2 vs 61.1 STILL; precision 34->62 at recall 58->60 vs geometric detector
- Tab 3: place view only F1 50.4, scene view only 54.3, both 62.4; SIFT registration covers only 59% of hypotheses (vs 99% pi3), F1 -4.5
- answers same / changed / UNSEEN
- domain: two videos of rooms (5+5 frames), static surroundings needed; not product close-ups
## 2612.03224 Seen but Overruled (Dec 2026) READ: 1,3,5,6, Fig 4 values
- 15 judges misjudge 37-84% of quadruples (human .91 quad acc); in 49-80% of failures evidence has right sign but response preference outweighs
- grounding prompts -1.2..+3.8 pts; attention/input edits incl. ViCrop -0.6..+4.0; CoT -6..-34; 1,024 visual tokens +0.2..+2.4
- read-out of hidden state fused with score +5.5..+29.1 (6 open judges), transfers to VL-RewardBench +5.9..+26.1
- Recusal: alpha .10, keeps 54-91% verdicts in distribution; on natural errors accepted-and-wrong > .10 for 5 of 7 judges, up to .34
- needs hidden states; no closed models
- STILL sec 6: appearance-based place finding (SIFT / trained VLM) finds 32-53% of unchanged vs only 7-26% of changed places ("registration paradox"); Limitations: recall bounded by proposer, place accuracy by 3D reconstruction
## 2405.14529 AnomalyDINO READ: 4.1, Tab 2, 3, App B start
- 1-shot image AUROC MVTec 96.6 (WinCLIP+ 93.1, PatchCore 83.4), VisA 87.4 (PatchCore 79.9); AUROC/F1-max/AP only, no low-FPR; limitation: detects only regions differing from the reference patches; aligned industrial photos
## VDiff-Bench 2609.06245, INS-MMBench: skimmed / snippet only, not cited
## 2608.25168 GLAD (MM 2026) READ: 1, 4.4-5, Tab 2,4,7,8; Real-IAD 2403.12580 Tab 2
- extra real views of same item: masking 3 of 5 views S-AUROC 92.37->90.12, S-AP 96.28->89.81; naive fusion can hide defects ("more cross-view information can actually hurt")
## ShiftSplit-AD 2608.27610: DINOv2 memory AUROC .9890 clean (4 MVTec cats) vs .6780 AeBAD-S real shift (->.7294) abstract + part
## CAVEAT for STILL: proposer (SceneDiff geometry) alone already has spec 91.7 on control pairs -> 93%->12% is geometry prefilter + local question together, not the question alone
## CAVEAT Kaputt refs: like-for-like is AutoGluonMM 46.26 -> AutoGluonMM-ref 13.32 (not 59.36 -> 13.32)
