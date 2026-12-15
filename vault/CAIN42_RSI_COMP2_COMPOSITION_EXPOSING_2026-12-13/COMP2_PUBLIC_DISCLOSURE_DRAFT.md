# COMP-2 public disclosure draft (not yet published)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External unaffiliated replications:** 0

## What was tested

We asked whether recursive forward selection can recover useful depth-3 compositions that
static all-lever execution cannot efficiently reproduce. We constructed a task family whose
solutions genuinely require depth-3 composition and verified that no depth-1/2 program in
the engine's search spaces fits the visible splits.

## What was demonstrated

* The family is valid: removing `el_three_stage_pipeline_synth` takes solve from 1.000 to
  0.000 (48/0, p = 3.6e-15); the lever alone solves 48/48.
* Forward selection recovers that single necessary lever (`FWD = {three_stage}`) and solves
  the held-out family at 1.000, equal to static ALL10.
* It does **not** recover all 10 levers (1 of 10), so the preregistered all-10 recovery
  hypothesis fails.
* Static ALL10 solves 48/48 at 826.7 ops; the 1-lever FWD bundle costs 833.5 ops. A static
  9-lever configuration without the beam solves 48/48 at **545.6** ops, the best measured
  configuration.

## What was not demonstrated

* No recursive-selection capability advantage: FWD and ALL10 tie on solve (0/0 discordant).
* No compute advantage: FWD is slightly slower than ALL10 and much slower than the 9-lever
  static configuration.
* No genuine primitive invention: the depth-3 lever is a hardcoded list of eight recipes,
  only two of which are true depth-3 compositions. The experiment validates the lever; it
  does not invent a new primitive.
* No third-order RSI: the prior SO-3 adaptive-trigger test remains NOT_SUPPORTED; no new
  third-order experiment was run here.
* No external replication. The included reproduction kit is internal/offline only.

## Headline

**Static all-lever execution is the strongest demonstrated architecture in this
experimental family. Recursive selection has no demonstrated value under the tested
conditions.** The result is a bounded negative for recursive selection and a bounded
positive for the causal role of depth-3 composition.
