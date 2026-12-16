# History Window — prospective averaging/checkpoint study

Freeze this protocol and INPUT_SPEC.json before experimental outcomes. Source: Harvey, Liaw and Randhawa, Tight analyses for subgradient descent I: Lower bounds, final OJMO2024, DOI10.5802/ojmo.31. The mathematical lower-bound constructions and the need for long suffixes belong to the authors. Own code only; no novel theorem, new optimizer or general practical-training improvement claim.

## Source reproduction

For each T∈{32,64,128,256,512,1024}, run both main c=1 anytime constructions in Sections3.1/4 and3.2/5. Strong: a_j=1/[2(T+1−j)], b_j=1, f(x)=max_i h_i·x+||x||²/2, eta_t=1/t. Lipschitz: a_j=1/[8(T+1−j)], b_j=sqrt(j)/(2sqrt(T)), f(x)=max_i h_i·x, eta_t=1/sqrt(t). h_i has a_j before its diagonal, −b_i on its diagonal,0after; final h_{T+1}=a. Domain is the unit Euclidean ball. Start x1=0, query the smallest active facet, update and actually project after each step. Compute active facets from objective scores, not by assuming the expected index. Save all x1…x_{T+1}, selected facets and objective values; verify them against source closed forms independently.

The known optimum is0at the origin. The initial x1is already optimal. Ordinary averages below use only produced points v_j=x_{j+1},j=1…N. Excluding x1avoids silently giving an oracle zero solution. This does not make these adversarial deterministic trajectories representative of neural training, noise or application data.

## Fixed query grid

For each family/T, query after N updates for N∈union({p−1,p,p+1: p∈{8,16,32,64,128,256,512,1024}}∪{T}), filtered to8≤N≤T, sorted and deduplicated.174family/T/Ncases total;10output rules each=1740recorded outputs. This grid deliberately includes both sides of power-of-two checkpoint changes. It is not independently sampled datasets. The paper's final-horizon lower bounds are checked only when N=T; do not apply them at earlier Nfor the fixed f_T construction.

## Output rules

1. Last produced iterate.
2. Uniform mean of all Nproduced iterates (ordinary running mean needs one aggregate vector).
3. Exact uniform suffix of ceil(N/2)points.
4. Exact uniform suffix of ceil(N/4)points.
5. Exact uniform suffix of ceil(sqrt(N))points.
6. Linearly weighted all-history mean, weights j for produced point j.
7. Bias-corrected EMA beta0.9over produced points.
8. Power-of-two prefix-checkpoint suffix: maintain running sum S_N and latest/previous snapshots at powers of two. Choose m=largest power of two≤floor(N/2); output(S_N−S_m)/(N−m).
9. Exact raw-history mean over precisely the same m+1…Nwindow as rule8. This strong control must tie rule8within tolerance; any apparent gain is not a quality improvement.
10. Best produced iterate by exact full objective value (earliest tie). This is a privileged objective-evaluation oracle, not a call-matched online method.

Rule8is an elementary checkpoint construction for inspection, not a claimed new streaming algorithm. At N≥8it retains3aggregate vectors (running sum and2snapshots) plus the current iterate; output/temporary arrays excluded from that retained-state count. Collector also retains full histories for auditing, so experiment-process memory is not4vectors. Raw-history suffix controls are implemented from saved histories. If a stop Nand suffix start are known beforehand, exact suffix averaging needs only1running aggregate; never claim a universal memory advantage over that known-stop setting. Checkpoint windows cover a different, usually longer suffix than the half-window control. They contain between one half and three quarters of produced points; quantify the resulting quality change honestly.

## Registered measurements

For every rule/case save output vector, objective gap to0, output norm, support interval/count or nonuniform-weight label, averaging-rule metadata, and relevant retained-aggregate-state accounting. Save all per-update objective curves for the actual trajectories. For checkpoint suffix, save m,N−m, retained snapshot times and max-coordinate discrepancy from the raw-history matched mean. Require matched max discrepancy≤5e−13and objective discrepancy≤5e−13for every case. This is the primary implementation-fidelity criterion.

Primary descriptive quality comparison: checkpoint suffix versus exact half suffix at the12N=Tcases; report better/tie/worse with absolute objective-difference threshold1e−12. Report signed values, all controls and all intermediate cases. No tuning to produce a win and no statistical population-confidence claim. Use same criterion for additional cases as descriptive only. Do not call a change of suffix support an optimizer advance. Source lower bound log(T/k)/(4T)or log(T/k)/(32sqrt(T)) is valid for each rule's most recent ksupport when N=T. Nonuniform all-history rules have k=Tand hence the trivial0bound. Verify source monotonic-increase lower bound for the Lipschitz family at every step.

## Independent validation and reproducibility

Pin Python3.14.7/NumPy2.4.4, float64. No randomness or GPU. Collector must be frozen before full trajectories run. Independent checker imports neither collector nor model: compute source closed-form iterates for every t/coordinate, reconstruct all output rules/values/support counts and all source-bound checks; check actual recurrence, norms, selected facets and saved statistics. Additionally check direct dense facet dot products at first32points and terminal point for each family/T; other objective evaluations use an independently implemented prefix formula. Relative tolerance2e−12, absolute2e−13for ordinary numerical checks; fixed matched criteria above, no widening after outcomes. Full scalar/rational calibration at T=4 is a source fixture, outside the registered grid.

Collect all runs to terminal before inspecting outcomes. Preserve first files/receipts, then run independent checker. A full fresh repeat writes a separate directory and must be byte-identical locally. Preserve first cloud failures if byte equality differs across platforms; distinguish saved validation from fresh reproduction. Freeze scientific seals before UI work. No substitution of projection-free or oracle-index-forced code for the requested actual recurrence.

## Application

An interactive averaging-history planner: choose construction/horizon/stop and rule; view actual objective trajectory, support interval/checkpoint boundary and output coordinates; compare to exact matched window and known-stop/storage caveats; export a source-bound review. Short finding/example first, derivation and source details behind disclosures. All174cases retained, no gain-only curation. No production-training promise, research-result rewriting or email sending.
