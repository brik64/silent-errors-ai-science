# Propuesta — errores silenciosos en pipelines de análisis escritos por agentes

Pregunta: ¿cuántos errores silenciosos introducen los agentes de IA cuando escriben pipelines de análisis científico, y cuánto reducen esa tasa las prácticas abiertas habituales?
Un error silencioso es un resultado numérico o de catálogo que parece válido, pero es incorrecto frente a una verdad conocida. Un fallo de ejecución o de sintaxis no cuenta como tal.
Banco de pruebas: fotometría de tránsitos de TESS con datos de MAST y un pipeline de referencia en Python, Astropy, Lightkurve y BoxLeastSquares. Los exoplanetas son solo el caso de prueba. No hay promesa de descubrimiento.
Dos brazos, sobre el mismo código generado: sin revisión (se ejecuta si corre) y comprobado (tests unitarios, tests de propiedades, comprobaciones de respuesta conocida con planetas confirmados, y revisión humana o de un segundo modelo).
Métricas: tasa de error silencioso antes y después de las comprobaciones, error de periodo, error de profundidad, tasa de falsos positivos en controles, y reproducibilidad con datos, versiones y semillas fijados.
Piloto de dos semanas para congelar el protocolo y estimar varianza. Este documento no contiene mediciones.
Corte interno: 7 de diciembre de 2026, 18:00 (Europe/Madrid). Punto de control externo: 8 de diciembre de 2026, sin hora ni huso publicados (UNKNOWN).
Repositorio recomendado: `silent-errors-ai-science`, en una organización de GitHub neutra o en una cuenta de usuario todavía por elegir. `ai-pipeline-silent-errors` sigue siendo una alternativa fuerte porque nombra la unidad que se puntúa.
Esto es solo una propuesta: no crea un repositorio, no se publica y no presenta una solicitud.

---

# Can we trust AI-written science? Measuring silent errors in agent-generated analysis pipelines

**Status.** Proposal only. Drafted 2026-11-28 (Europe/Madrid). This file does not create a repository, does not publish a paper, and does not submit an application to any programme.

**Working title.** Can we trust AI-written science? Measuring silent errors in agent-generated analysis pipelines.

## Abstract

Analysis code written by an AI agent can exit cleanly and still return the wrong scientific number. In this protocol a silent error is a completed run whose numerical or catalogue output is plausible and wrong when compared with a known ground truth: a wrong period, a wrong transit depth, or a false positive. A crash, a timeout, or a schema failure is not a silent error. Those events are counted in their own rates so they cannot dilute the quantity this study is about.

The question is general across the sciences. The measurement uses one convenient public testbed: transit recovery on TESS light curves from the Mikulski Archive for Space Telescopes (MAST), with a human-written reference pipeline in Python, Astropy, Lightkurve, and Astropy's `BoxLeastSquares` implementation of the box-fitting periodogram of Kovács, Zucker, and Mazeh (2002). Confirmed planets supply known answers. The testbed is not a search for new planets, and this protocol states no discovery claim.

Several models receive one frozen prompt and write pipelines in that stack. The unreviewed arm executes a pipeline when it runs and scores it against ground truth. The checked arm takes the same generated code and applies ordinary open-source practice before any result is trusted: unit tests, property tests, known-answer checks on a calibration split of confirmed planets, and human and/or second-model code review. The primary comparison is the silent period-error rate among completed unreviewed runs versus the residual silent period-error rate among runs that pass those checks. Depth error, a false-positive rate on signal-destroyed controls, and practical reproducibility under pinned data, package versions, and seeds are specified alongside. Evaluation labels for held-out planets are withheld from the prompt, the tests, and the reviewer packet.

No rate in this document is a measurement. A two-week pilot is specified to freeze the protocol, attempt a data-access dry run, and, if model access exists, estimate how often runs complete and how often silent errors appear. An internal writing cut for that pilot is 2026-12-07 18:00 CET (Europe/Madrid). No application is made by this work.

## Principal investigator / author

**Carlos J. Perez — N Research Lab.** ORCID: [0009-0002-7119-1812](https://orcid.org/0009-0002-7119-1812). Contact: [contact email — private, added at submission].

The degree (BSc in Physics) appears only in an "About the author" line in the companion paper draft, not in the byline. The degree-granting university is not listed as an affiliation. No doctoral title is used. No institutional postal address is stated.

## Background and motivation

A computational result is only as trustworthy as the pipeline that produced it. Peng (2011) argued that computational science has to treat that pipeline as part of the result, in a form that other people can rerun, not only as a prose description of what was done (https://doi.org/10.1126/science.1213847). The present protocol takes that requirement into the case where the pipeline's author is an AI agent.

Concern about reproducibility is already widespread among working scientists. Baker (2016) is a *Nature* news feature, not a research article, reporting a survey of 1,576 researchers (https://doi.org/10.1038/533452a; a correction dated 28 July 2016 fixed swapped labels on a graphic). This proposal does not repeat the survey's percentages and does not treat a news feature as an estimate of the error rate of AI-written code.

Separate empirical work has documented defects in code emitted by large language models. Tambon, Moradi Dakhel, and colleagues (2025) report an empirical study of bugs in code generated by large language models (*Empirical Software Engineering*, 30, article 65; https://doi.org/10.1007/s10664-025-10614-4; preprint https://doi.org/10.48550/arXiv.2403.08937). Dou and colleagues' preprint "What's Wrong with Your Code Generated by Large Language Models? An Extensive Study" (arXiv:2407.06153; https://doi.org/10.48550/arXiv.2407.06153) is optional context only. Comments on that arXiv record, checked 2026-11-28, say the paper was accepted by *SCIENCE CHINA Information Sciences*. The journal DOI was not independently recorded in this pass, so only the arXiv edition is cited. Neither paper is a measurement of silent errors in astronomical pipelines. Their rates are not imported here.

The failure mode this protocol isolates is narrower than "the code has bugs". A syntax error or a crash is visible. A silent error is not: the program finishes, writes a period or a depth or a catalogue row, and that row is wrong relative to a known answer. In a scientific setting the artefact looks like a result. The scientific question is how often that happens when agents write an analysis pipeline, and how much the rate changes when the same code is subjected to tests, known-answer checks, property tests, code review, and a reproducibility pin before anyone trusts the number.

Exoplanet transits are the testbed because the data are public, the reference tools are ordinary open-source astronomy software, and confirmed planets provide answers that do not have to be invented for the study. Passage of a check suite on this testbed is evidence about this testbed. It is not evidence about a new detection method, and it is not evidence that the same rates will hold in another field.

## Research question

**Primary question.** When AI agents write a scientific analysis pipeline from a shared prompt, what is the rate of silent errors against known ground truth, and how does that rate change once unit tests, property tests, known-answer checks, and code review have been applied to the same code?

**Operational form.**

- Let a *completed* run be an execution that finishes inside a pre-declared time limit and emits the required output schema (a transit claim, a period, and a depth).
- Let a *silent error* on a confirmed-planet target be a completed run whose recovered period, after a frozen alias rule, disagrees with the pinned catalogue period by more than a frozen tolerance, on a target the human reference pipeline can recover. A wrong depth is a secondary silent error, defined below. A false positive is a silent error on a control, defined below.
- The unreviewed arm estimates the silent-error rate among completed runs, with no quality gate between execution and the score.
- The checked arm estimates the residual silent-error rate among completed runs that also pass the named gate (tests, known-answer checks on a calibration split, and review). The gate does not see the held-out labels used for that residual rate.

**Hypotheses, as directions only.** If the gate rejects faulty pipelines more often than it rejects sound ones, the residual silent period-error rate in the check-passing subset will be lower than the silent period-error rate in the unreviewed completed set. The size of that drop is UNKNOWN. The direction itself can fail: a weak gate, a leaked answer, or a tolerance that accepts almost everything would shrink the drop toward zero. A second expectation, also unquantified, is that a substantial share of agent outputs will fail by crash, timeout, or schema mismatch. Those failures matter for practice and are reported separately. They are not silent errors.

This protocol does not hypothesise a ranking of model vendors.

## Test case

**Task.** Recover the dominant transit period and a transit depth from a pinned TESS light curve, and state whether a transit is claimed.

**Why this task.** TESS was designed as an all-sky transit survey (Ricker et al. 2015, https://doi.org/10.1117/1.JATIS.1.1.014003). The TESS Objects of Interest catalogue from the prime mission lists candidates, including previously known planets that TESS recovered (Guerrero et al. 2021, https://doi.org/10.3847/1538-4365/abefe1). Candidates are not the primary ground truth. Confirmed planets are. The scientific content of the test is period recovery and depth recovery with a standard tool, which is enough to score silent errors. It is not a new transit-search algorithm.

**Reference stack, fixed for the study.**

- Language: Python.
- Libraries: Astropy (Astropy Collaboration 2013, https://doi.org/10.1051/0004-6361/201322068; later Astropy collaboration papers exist and were not re-checked for this proposal, so they are not cited), Lightkurve (Lightkurve Collaboration 2018, ascl:1812.013, https://lightkurve.github.io/lightkurve/about/citing.html, ADS https://ui.adsabs.harvard.edu/abs/2018ascl.soft12013L; no journal DOI is cited because none was required or verified), and Astropy's `BoxLeastSquares`, an implementation of the box-fitting algorithm of Kovács, Zucker, and Mazeh (2002, https://doi.org/10.1051/0004-6361:20020802).
- Installed versions: UNKNOWN until a lockfile is written. The pilot freezes that lockfile before any scored agent run.

**Human reference pipeline.** People write it, review it, and attach tests. It downloads or reads a pinned official TESS light curve, prefers the PDCSAP flux, runs box least squares on a declared period grid, and emits the same schema the agents must emit. It is the comparison baseline and the instrument that decides which targets are recoverable. It is not offered as a new method and it is not ground truth. Ground truth for planet parameters is the pinned confirmed-planet table.

**Agent pipelines.** Several models receive the same prompt and write code in the same stack. The prompt identifies the data, the schema, the allowed libraries, and the scientific request (period in days, depth as a flux fraction, a boolean transit claim). The prompt does not contain catalogue periods or depths for any evaluation target. A run that leaves the stack is a non-completion in the primary analysis and is listed in an appendix. The number of models is UNKNOWN until access is known. No single writer model serves as the quality gate.

## Data

**Archive.** TESS light curves hosted at MAST.

- MAST home: https://mast.stsci.edu/
- TESS at MAST: https://archive.stsci.edu/tess/
- Data-use policy, read 2026-11-28 at approximately 14:17 CET (Europe/Madrid): https://archive.stsci.edu/publishing/data-use

**Licence, as stated on that policy page at that reading.** Most MAST-hosted mission data are public domain and licensed CC0 under NASA policy. Publications are expected to acknowledge the mission and, usually, STScI. This proposal carries that acknowledgement forward. It does not re-license NASA FITS products under the code licence. The code licence is a separate, still open choice (see the repository section). Nothing here is a legal opinion.

**Exclusive access.** The study uses only observations whose exclusive-access period has expired. Before a file enters the pin list, the protocol requires a positive check that the exclusive-access period is over. The exact MAST metadata field used for that check is UNKNOWN until the first record is inspected; the field name and the value will be copied into the pin log. If the check is ambiguous, the file is excluded.

**Products.** Official TESS PDCSAP light curves are the primary series. SAP light curves are a pre-declared sensitivity analysis, not a second primary. Each file is stored with its MAST access date, its filename, and a content hash.

**What is not in the testbed.** DSS and GSC imaging are not used. Those products are under CC BY-NC-SA 4.0, and for-profit use is forbidden. The testbed stays on TESS mission light curves from MAST.

**Labels.**

- Primary labels: confirmed planets, taken from the live NASA Exoplanet Archive or from the MAST TOI table, with the access date pinned. The canonical URL of the NASA Exoplanet Archive was not recorded in the fact pack for this proposal (UNKNOWN). It will be written into the pin log when the table is downloaded.
- Guerrero et al. (2021) document the TOI catalogue. A TOI is a candidate until it is confirmed. TOI disposition is context. It is not the primary known answer.
- For each confirmed planet the pin log records the catalogue period and, when the table provides one, a transit depth in fractional flux. If the table provides a radius ratio and not a depth, that target contributes to the period metric only, unless a depth conversion is written down before scoring. No conversion formula is assumed in this proposal (UNKNOWN which columns the chosen extract will contain).
- Catalogue uncertainties, when the extract contains them, enter the tolerance rule below. They are not ignored.

## Methods and workflow

The only intervention is ordinary open-source practice applied, or not applied, before a generated result is trusted. There is no new language and no new detection algorithm.

### Objects

- **Target.** A pinned light curve, either a confirmed-planet series, a calibration series, or a control.
- **Generation.** One model call under the frozen prompt and the recorded decoding settings, producing one source tree.
- **Run.** One execution of one generation on one target inside the pinned environment.
- **Gate G.** The conjunction of: the unit tests pass; the property tests pass; the known-answer checks on the calibration split pass; the review rubric returns ACCEPT. G is computed without held-out labels.

### Arm U (unreviewed)

The generation is executed as written. If it completes, its schema is scored against ground truth. Nobody edits it. Failing tests do not exist in this arm, because the tests are the intervention.

### Arm C (checked)

The same generation, unmodified, is submitted to gate G.

- **Unit tests.** Schema and engineering invariants: the reader returns time and flux of equal length; the declared period lies on the pipeline's declared search interval; a claimed depth lies in (0, 1); required fields are present and finite; the count of non-finite flux samples dropped by the pipeline is reported. These tests do not know the true period.
- **Property tests.** Invariants on synthetic data. On a noiseless periodic box of injected period and depth, with the injection parameters stored outside the agent prompt, the pipeline's period matches the injection under the frozen alias rule and within the frozen tolerance, and its depth matches within the depth tolerance. A second invariant: box-least-squares power at the injected period exceeds power at a second period offset by a constant that is written in the test file before any agent run (the numeric offset is UNKNOWN until that file exists). Synthetic tests use the public libraries. They are not a substitute for held-out planets.
- **Known-answer checks.** Calibration confirmed planets only. The check passes if the period error on each calibration target is within tolerance under the alias rule. The calibration identities and the held-out identities are disjoint. The test process that implements G cannot import the held-out table. That separation is a scripting rule, so the gate is not "the same planets scored twice".
- **Code review.** A human reviewer, a second model, or both, using a rubric frozen before the first scored generation. The reviewer packet contains the source, the unit-test log, the property-test log, and the calibration known-answer log. It does not contain held-out periods, held-out depths, or the held-out target list. The rubric's primary output is ACCEPT or REJECT. Comments are stored. For the primary estimand, REJECT drops the generation from the trusted set and does not trigger an edit.

Same-model review (the writer model also reviews) is a labelled sensitivity cell, not the primary gate. The primary review is a human, or a second model that is not the writer. Which person or which second model will be available is UNKNOWN.

### What the primary arms do not include

A revision loop, in which a reviewer edits the agent code or the agent regenerates after comments, estimates a different quantity: the error rate of agent-plus-editor, which depends on editor skill. If that quantity is wanted later, it is stored as arm R and is not pooled with arm C. Arm C leaves the generated source unchanged.

### Alias rule (frozen convention)

Box least squares can peak at a harmonic of the true period. The scoring rule therefore selects the factor in the set {1/2, 1, 2} that minimises the relative period error, and it records which factor was used. The set is deliberately small so that a match is not automatic. Widening it after seeing results would lower the error rate by construction. Any change after the first scored agent run marks the affected numbers exploratory.

This alias set is a convention of the protocol. It is not a claim about what Kovács et al. (2002) tabulated.

### Tolerances

τ_P (period) and τ_δ (depth) are UNKNOWN today. Before any agent is scored, both are frozen from the human reference pipeline on the calibration split:

- τ_P is the larger of (i) a pre-declared quantile of the human reference's absolute relative period residuals on calibration targets and (ii) the catalogue period uncertainty for that target, when the pinned table provides one.
- τ_δ follows the same pattern when a fractional-flux depth exists in the table.

The quantile level is a decision at freeze time (UNKNOWN until then). Tolerances are not tuned on agent output.

### Recoverable set

Let H be the held-out confirmed planets. Let R be the subset of H on which the human reference pipeline's period error is within τ_P. Primary period scoring for agents uses R. Targets in H outside R are reported as method-limit cases: the reference stack, as specified here, did not recover them. They stay out of the primary silent-error denominator so that an agent is not charged for a failure the baseline shares. This conditions every primary rate on recoverability by this stack. The condition is a limitation, stated again below.

### Controls

- **Primary false-positive control.** For a pinned light curve, shuffle the flux values against the fixed time stamps with a recorded seed. Coherent dips are destroyed. Correlated noise is destroyed as well, so this is a strict periodicity null, not a simulation of TESS systematics. A completed run with `transit_claimed = true` is a false positive.
- **Secondary sign control.** Subtract a robust location, multiply the residual by −1, and add the location back. A dip search that still claims the original period is counted in a separate rate. It is not pooled into the primary false-positive rate.
- **Exploratory catalogue-negative set.** Targets with no confirmed planet in the pinned extract. A transit claim on these targets is reported as a claim rate only. Absence from the extract is not proof that no transit exists, so this set is not the primary false-positive denominator.

The human reference pipeline is run on the same controls before any agent score is trusted. If the reference itself claims transits on the shuffled series at a high rate, the control or the reference is not ready, and agent scoring waits. "High" is qualitative until a ceiling is frozen at the same time as the tolerances (UNKNOWN today).

### Blinding and leakage

Held-out labels are used only by the scoring script, which is a different entry point from gate G. The prompt hash is stored. Few-shot examples, if any are added later, may contain only synthetic series whose parameters are not the evaluation answers. Adding a real evaluation planet to the prompt restarts the confirmatory label for that planet.

A human reviewer, or a model, may still recognise a public target from a TIC identifier or from the light curve itself. The protocol does not pretend otherwise. Target selection follows a written rule (exclusive access expired, PDCSAP available, confirmed planet, reference-recoverable), not fame. Recognition, if the reviewer notices it, is written into the review log and those targets are flagged in the analysis.

### Environment pin

Each scored batch records: prompt hash; model provider; model name; snapshot or version identifier if the provider returns one (otherwise version = UNKNOWN and the call date is the stratum); decoding parameters; seed if the API provides one; call time in Europe/Madrid; Python version; lockfile hashes; FITS content hashes; MAST access date; OS. A container digest is recorded when a container is used. The compute host is UNKNOWN and is not prescribed.

## Metrics

All metrics are proportions or errors computed from logged runs. None have been measured. Where a denominator would be zero because the pilot has not run, the result is reported as not run. A not-run cell is not a rate of zero.

**Completion.** Unit: generation, or generation × target, stated whenever a rate is quoted. Numerator: runs that finish inside the time limit and emit the schema. Denominator: runs attempted. The complement (crash, timeout, schema failure) is the non-completion rate.

**Estimand A — unreviewed silent period-error rate.** Unit: completed run on a target in R. Numerator: completed runs whose alias-adjusted relative period error exceeds τ_P. Denominator: completed runs on R. This is the silent-error rate before checks, for the primary scientific quantity (period).

**Estimand B — residual silent period-error rate.** Unit: completed run on a target in R that also passed gate G. Numerator: those runs whose alias-adjusted relative period error exceeds τ_P. Denominator: completed check-passing runs on R. This is the silent-error rate after checks: errors among results the protocol would treat as trusted. Runs rejected by G do not enter this denominator. They are counted in estimand C instead.

**Estimand C — gate sensitivity and false rejection.** Among completed runs on R, the gate's sensitivity is the fraction of estimand-A failures that G rejects. The gate's false-rejection rate is the fraction of completed runs that meet τ_P and that G nevertheless rejects. These two fractions use held-out labels only at analysis time. They describe the gate. They are not averaged into B.

**Depth error.** On targets where the pinned table has a fractional-flux depth, the relative depth error is |δ_hat − δ_cat| / δ_cat. The silent depth-error rate uses τ_δ and the same arm definitions as A and B, on the subset of R with a depth label. Coverage (how many targets had a usable depth) is reported as a count. Depth is secondary because detrending, dilution, and the catalogue's depth definition can move δ without a period error. The protocol does not pick a limb-darkening law for the primary endpoint.

**Period error, as a magnitude.** Median and interquartile range of the alias-adjusted relative period error, by arm and by model, on R. Magnitudes sit beside the binary rates so that a tolerance choice can be inspected later. Changing τ after seeing agent results is exploratory.

**False-positive rate.** Primary: among completed runs on seed-shuffled controls, the fraction with `transit_claimed = true`. Reported for arm U (all completed runs) and for arm C (completed and check-passing). The sign-inverted control has its own fraction. The catalogue-negative set has a claim rate, labelled exploratory.

**Composite silent-error indicator.** Secondary only. A completed run is positive if it fails the period rule on R, or fails the depth rule where depth exists, or is a primary false positive on its matched shuffled control. The composite is easier to read and easier to misunderstand. A and the primary false-positive rate remain the reported pair.

**Practical reproducibility.** Two executions of the same pinned generation, same FITS hashes, same lockfile, and same recorded seeds, agree practically if their periods match within τ_P and their depths match within τ_δ on the same target. The practical-reproducibility rate is that agreement fraction. Bit-for-bit reproducibility is the fraction of those pairs whose output artefact hash matches. Bit-for-bit agreement is reported when it happens. It is not required for the practical endpoint, because library and processor differences can change low-order bits while leaving the scientific quantities inside tolerance. If the model API has no seed, regeneration is not a controlled rerun; the log says seed UNKNOWN and those calls stay out of the reproducibility denominator.

**Stratification.** Every primary rate is shown per model. A pooled rate, if one is published in the full study, gives each model equal weight so that a model with more generations does not dominate. The pilot is not required to pool.

**Uncertainty.** For the full study, uncertainty for a binomial estimand is a two-sided Clopper-Pearson interval, and dependence across targets that share a generation is handled by a cluster bootstrap at generation level. The pilot may be too small for that bootstrap to be informative. The pilot therefore publishes counts (k and n) first and intervals second, and it does not use a p-value as a stopping rule.

**Expected directions, restated as falsifiable signs.** The protocol expects estimand B to sit below estimand A if G is doing any work, and it expects sensitivity of G (estimand C) to sit above the false-rejection rate. It does not expect a numeric delta. Observation of B near A, with a gate that rarely rejects, would falsify the hope that these checks change what a reader should trust. Observation of a large drop in B that disappears when the calibration planets are removed from G would indicate leakage, not a working check suite.

## How AI models would be used

Candidate models would be used in two places, both ordinary, both logged.

1. **As writer models.** Each model receives the same frozen prompt and writes a pipeline in the reference stack. Its generations enter arm U and arm C under its own stratum. Decoding settings, call time, and any snapshot identifier the API returns are pinned. If the API returns no snapshot identifier, the model version for that call is UNKNOWN.
2. **As an assistant for protocol and literature notes.** A model may be asked to summarise logged failures or to draft text that a person then checks against the pinned papers. Notes from that use are not measurements. They do not enter estimands A–C. Literature claims in the paper have to point at a DOI or a stable URL from the reference list below, not at an unverified model summary.

No writer model is the quality gate. Using a model to review its own pipelines is allowed only in the same-model sensitivity cell. This document does not send mail and does not submit an application.

## Evaluation protocol

**Order of operations.** The order is part of the method. Later steps do not revise earlier freezes except by marking the batch exploratory.

1. Decisions on byline, hosting, and the tolerance quantile.
2. Freeze the prompt, the schema, the lockfile, the alias set, the split rules, and the review rubric.
3. Build the confirmed-planet pin and the MAST file pin. Drop any series still inside exclusive access.
4. Split confirmed planets into calibration and held-out lists with a recorded seed, before agent calls.
5. Run the human reference pipeline. Freeze τ_P and τ_δ from calibration residuals and catalogue uncertainties. Define R from the held-out list.
6. Run the human reference on shuffled controls. Proceed to agent scoring only if that baseline false-positive behaviour is acceptable under the frozen ceiling.
7. Collect generations. Score arm U (estimand A, depth, false positives, completion).
8. Apply gate G to the unmodified sources. Score arm C (estimand B) and estimand C.
9. Re-run a pre-declared subset for practical reproducibility.
10. Write counts, then rates, by model. No cell that was not run is filled with zero.

**Analysis populations.**

| Population | What is scored | Held-out labels visible to the agent or the gate? |
| --- | --- | --- |
| Calibration planets | Gate G known-answer checks; tolerance setting | Yes, inside G only |
| Held-out recoverable set R | Estimands A, B, and C for period; depth where labelled | No |
| Shuffled controls | Primary false-positive rate | No planet label is applicable |
| Sign-inverted controls | Secondary rate | No |
| Catalogue-negative targets | Exploratory claim rate | No |

**Sample size — two-week pilot (PLAN, not a measurement).**

The pilot exists to show that the pin, the reference pipeline, the schema, and the gate can be executed, and to replace the UNKNOWN base rate with a count. It is not sized to detect a pre-chosen difference between A and B. A power calculation today would require a base rate this study has not measured.

Proposed integers, set by the two-week calendar rather than by a formula, to be confirmed or replaced at the 2026-12-04 freeze:

- 4 calibration confirmed planets and 4 held-out confirmed planets, fewer if exclusive access, missing PDCSAP, or the recoverability cut leaves fewer.
- 4 shuffled controls, one matched to each held-out series, plus the sign-inverted series as secondary.
- Up to 3 writer models, if APIs can be called, and 3 generations per model.

Floor: if fewer than 3 targets remain in R, the pilot reports a methods dry run and does not present a rate as informative. If no model API is called before time runs out, agent estimands are reported as not run.

These integers are planning choices. They are not observations, and they are not a claim that the rates will be precise.

**Sample size — full study (months, PLAN).**

After the pilot, the observed completion fraction and the observed estimand A are inputs to a sample-size calculation for binomial intervals on A and on B, with a cluster bootstrap at generation level in the analysis that follows. The target interval width is a decision and is UNKNOWN now. Models stay equally weighted. Calendar length is several months after the pilot. The start date is UNKNOWN. It depends on data access, model access, and a decision to continue. No budget is claimed.

**Confirmatory versus exploratory.** Numbers computed under the frozen prompt, frozen splits, frozen tolerances, and unmodified arm C are confirmatory for this protocol. Numbers after a prompt edit, a tolerance edit, an alias-set edit, or a code edit are exploratory and labelled as such in the same table.

## Limitations

- **One task distribution.** Rates apply to transit period and depth recovery in this stack, on targets the human reference can recover. They do not automatically transfer to other pipelines, other archives, or other sciences. Transport is a later empirical question, not a conclusion of this design.
- **Ground truth is a catalogue.** Confirmed-planet parameters can be revised. A disagreement between a correct re-reduction and a stale catalogue value would look like a silent error. Mitigation: pin the access date, store the catalogue version or query, and flag targets where the human reference and the agent agree with each other and both disagree with the catalogue. Those targets are reported as discordant-catalogue cases, not folded quietly into estimand A.
- **Common-mode library failure.** The reference and the agents share Astropy and Lightkurve. A shared mistake can make both match each other and both miss the catalogue, which the method-limit category is meant to catch, or both match a wrong catalogue value, which this design cannot see.
- **Depth is definition-dependent.** PDCSAP detrending, crowding, and the catalogue's depth convention can differ. Period is the primary endpoint for that reason. Depth coverage may be incomplete (column availability UNKNOWN until the extract is pinned).
- **Controls are harsh.** Shuffling removes real TESS red noise as well as transits. A low false-positive rate on shuffled data can coexist with false positives on realistic stellar variability. The control answers the question it is written to answer, and no wider one.
- **Recoverability filter.** Conditioning on R removes targets this stack cannot handle and makes the agent task easier than "all TESS stars". The fraction removed is itself a result the pilot must report.
- **Gate leakage and reviewer memory.** Separation of calibration and held-out lists fails if a script imports the wrong table or if a prompt is edited to include answers. Public targets can be recognised. Both are recorded, not assumed away.
- **Review is not an edit.** Arm C's residual rate is the rate among generations that pass G without being rewritten. It understates what a careful scientist might achieve by editing, and it overstates safety if readers interpret "reviewed" as "rewritten by an expert". Arm R exists so that those meanings are not mixed.
- **Model non-stationarity.** A provider can change weights between calls. Without a snapshot identifier, two calls a day apart are not replicates. The protocol stratifies by snapshot or, failing that, by date, and does not pool across an unannounced change.
- **Prompt brittleness.** One frozen prompt estimates one prompt. A second prompt is a different study, or an exploratory arm.
- **Pilot precision.** With the proposed pilot integers, intervals will be wide. A small pilot can show that silent errors occur, or that runs rarely complete. It cannot support a fine comparison of models.
- **No discovery claim.** Nothing in the scoring procedure is a planet search. Known answers are inputs. New candidates, if a pipeline emits them, are out of the estimands.

## Risks

**Data access.** MAST may be unreachable, a TIC may lack PDCSAP for the sector one hoped to use, or Lightkurve's cache may not match a fresh download. Mitigation: content hashes, a pinned access date, and a rule that missing files shrink the sample rather than being replaced quietly. The dry run on 2026-12-05 is the first measurement of this risk. Its outcome is UNKNOWN.

**Exclusive access.** Including a series whose exclusive-access period has not expired would break the data condition of the study. Mitigation: exclude on ambiguity; record the metadata field once it is known. The field name is UNKNOWN in this draft.

**Licence.** Mission FITS are used under the MAST / NASA terms read on 2026-11-28, not under the repository's code licence. Acknowledgements of TESS and, usually, STScI are part of the paper, not an optional footer. DSS/GSC are excluded because of their licence. The code licence itself (Apache-2.0 or MIT are the two OSI candidates) is not chosen. Legal review of that choice is PENDING (UNKNOWN / PLANIFICADO). This section does not state a legal conclusion.

**Statistical power.** The two-week pilot is underpowered for a precise A-versus-B contrast by design. Treating a pilot gap as a stable effect size would overstate the evidence. Mitigation: publish k and n, skip p-value stopping rules, and postpone sample-size claims until the pilot counts exist. The full study's target interval width is UNKNOWN, so the full study's n is UNKNOWN.

**Contamination of the checked arm.** Four concrete forms:

1. Held-out periods leaking into the prompt, the unit tests, the property tests, the known-answer checks, or the reviewer packet. That leak makes estimand B optimistic.
2. Editing the generated source during review and still calling the result arm C. That mixes in human or second-model authorship.
3. Same-model review sharing the writer's blind spots, which moves estimand C toward a self-check.
4. Retuning tests or tolerances after agent outputs are visible, which lets the gate chase the sample.

Mitigation is the freeze order, the separate scoring entry point, unmodified sources in arm C, a different reviewer for the primary gate, and an exploratory label on anything changed after the first scored generation. A sensitivity table will recompute B with calibration known-answer checks removed, so a drop that exists only when the gate sees planet answers is visible.

**Model versioning.** Missing snapshot identifiers collapse "the model" to a name plus a date. Mitigation: store every identifier the API returns; when none is returned, set version to UNKNOWN; do not average across dates if the provider's changelog, or the response metadata, indicates a change. Changelog access is itself UNKNOWN until the account exists.

**Programme timing.** The internal cut and the public "Dec 8" string can be misread as a results deadline. They are not. The cut dates the protocol write-up. Measured rates may still be "not run" on that date.

## Two-week pilot plan

Times below are Europe/Madrid. The pilot window is 2026-11-30 through 2026-12-13 (fourteen days). The internal cut sits inside that window and applies to the write-up, not to a promise of measured rates.

| Date | Milestone |
| --- | --- |
| 2026-11-28 | This proposal drafted. Status: proposal only. No repository, no application. |
| 2026-11-30 | Hosting and licence shortlist questions (byline, degree and ORCID closed 2026-11-28). Unanswered items stay UNKNOWN in anything shared outward. |
| 2026-12-01 | Freeze prompt v0, output schema, stack constraint, and target-inclusion rule (expired exclusive access, PDCSAP available, confirmed planet). Lockfile versions recorded or explicitly left UNKNOWN if install is blocked. |
| 2026-12-02 | Human reference pipeline specified: read pinned PDCSAP, run `BoxLeastSquares`, emit the schema. Unit-test and property-test list written. No agent calls. |
| 2026-12-03 | Calibration versus held-out split rule and control construction (shuffle seed, sign inversion) written. Scoring entry point separated from gate G. |
| 2026-12-04 | Metric definitions in this document checked against the scoring spec. Pilot integers (4 + 4 targets, up to 3 models, 3 generations) confirmed or replaced. Tolerance quantile chosen or left UNKNOWN with a dated owner. |
| 2026-12-05 | Dry run: one confirmed planet, human reference only, MAST download, exclusive-access check, content hash. Outcome UNKNOWN until that run. |
| 2026-12-06 | Assemble the pilot write-up: protocol, pin log from the dry run, and an explicit "agent arms not run" statement if that is still true. |
| 2026-12-07 18:00 CET | **Internal cut.** The pilot write-up is privately ready for a decision. This cut does not authorise submission. |
| 2026-12-08 | External checkpoint date. Clock time UNKNOWN. Timezone UNKNOWN. No application is made by this work. |
| 2026-12-08 to 2026-12-13 | Only if model access has been separately granted: collect the planned generations, run arm U and gate G, and record counts. If access is absent, this block stays not run. |
| 2026-12-13 | Pilot stops. Deliverable is a lab notebook of counts or an explicit not-run record, plus the frozen protocol. No leaderboard and no discovery list. |

A months-long full study is not scheduled beyond the sample-size rule in the evaluation section. Its start is UNKNOWN.

## Repository

This file is a proposal. A later public release, if authorised, would use a standard OSI code licence. Apache-2.0 or MIT are the candidates; the choice is not made, and legal review is still pending. FITS and other MAST products keep the NASA / MAST / CC0 status described above and are not re-licensed by the code licence. A later README should carry the TESS and STScI acknowledgements.

## References

Only sources checked for the fact pack dated 2026-11-28, approximately 14:44–14:47 CET (Europe/Madrid), plus the MAST policy page read earlier the same day. Volumes and DOIs below are those recorded in that pack. No other source is cited.

1. Kovács, G., Zucker, S., & Mazeh, T. 2002. "A box-fitting algorithm in the search for periodic transits." *Astronomy & Astrophysics*, 391, 369–377. https://doi.org/10.1051/0004-6361:20020802 — arXiv:astro-ph/0206099.
2. Ricker, G. R., Winn, J. N., Vanderspek, R., et al. 2015. "Transiting Exoplanet Survey Satellite." *Journal of Astronomical Telescopes, Instruments, and Systems*, 1, 014003. https://doi.org/10.1117/1.JATIS.1.1.014003 — arXiv:1406.0151.
3. Guerrero, N. M., Seager, S., Huang, C. X., et al. 2021. "The TESS Objects of Interest Catalog from the TESS Prime Mission." *The Astrophysical Journal Supplement Series*, 254, 39. https://doi.org/10.3847/1538-4365/abefe1 — published 2021 June 9, as verified on IOPscience for the fact pack. The catalogue lists candidates (TOIs), including previously known planets recovered by TESS.
4. Astropy Collaboration (Robitaille, T. P., Tollerud, E. J., Greenfield, P., et al.) 2013. "Astropy: A community Python package for astronomy." *Astronomy & Astrophysics*, 558, A33. https://doi.org/10.1051/0004-6361/201322068. Later Astropy collaboration papers (2018, 2022) were not re-verified in the fact-pack pass and are not cited.
5. Lightkurve Collaboration 2018. "Lightkurve: Kepler and TESS time series analysis in Python." Astrophysics Source Code Library, ascl:1812.013, bibcode 2018ascl.soft12013L. https://lightkurve.github.io/lightkurve/about/citing.html — https://ui.adsabs.harvard.edu/abs/2018ascl.soft12013L. No journal DOI is stated.
6. MAST data-use policy (not a journal article). https://archive.stsci.edu/publishing/data-use — read 2026-11-28, approximately 14:17 CET. MAST home: https://mast.stsci.edu/ . TESS at MAST: https://archive.stsci.edu/tess/ .
7. Baker, M. 2016. "1,500 scientists lift the lid on reproducibility." *Nature*, 533, 452–454. https://doi.org/10.1038/533452a. News feature on a survey of 1,576 researchers, not a research article. PMID 27225100, as recorded in the fact pack. A 28 July 2016 correction fixed swapped labels on a graphic.
8. Peng, R. D. 2011. "Reproducible research in computational science." *Science*, 334, 1226–1227. https://doi.org/10.1126/science.1213847. PMID 22144613, as recorded in the fact pack.
9. Tambon, F., Moradi Dakhel, A., et al. 2025. "Bugs in large language models generated code: an empirical study." *Empirical Software Engineering*, 30, article 65 (issue 3). https://doi.org/10.1007/s10664-025-10614-4. Published 13 February 2025, as recorded in the fact pack. Preprint: https://doi.org/10.48550/arXiv.2403.08937 (arXiv:2403.08937).
10. Dou, S., et al. "What's Wrong with Your Code Generated by Large Language Models? An Extensive Study." arXiv:2407.06153. https://doi.org/10.48550/arXiv.2407.06153. Preprint only for this proposal. The journal DOI was not independently recorded in the fact-pack pass.
