# Contributing to the Collatz research project

[简体中文](CONTRIBUTING.md) · **English**

We welcome reviews of arguments, counterexamples, and improvements to verification programs. Pick a specific claim from the [current research questions](README.en.md#research-handoff) or the [stage index](notes/stages.md). If you spot a problem, feel free to open an issue even if you do not have a fix.

## Reporting a problem

- **Mathematical arguments.** Link to the note and section, then identify the first step you question. Specify the range of starting values, the step convention, and which parameters may vary with the starting value.
- **Computations.** Include the command, Python or compiler version, and expected and actual results. For short orbits, list each step. Remove local paths and account details from logs.
- **References.** Link to the original source, identify the version and theorem number, and explain which assumptions apply. The [literature review](notes/baseline.md) records references and gaps in independent verification.

For example, $m=2^{40}+47$ refutes the [height-restricted confluence claim](notes/confluence-guide.md#合流检查与固定深度的边界) for $H=B=8$, yet it drops below its starting value on odd step 34. Naming the exact bounds makes it clear which conclusion needs revision.

## Reproducing results and proposing changes

Run `python -B -O -m unittest discover -v` from the repository root with Python 3.11 or later. To include routine certificates and archived tables, run `python run_tests.py`. See the [additional commands](notes/verification.md#专项检查) for confluence, record points, and native enumeration. The [CI workflow](.github/workflows/verify.yml) runs the routine suite and replays three confluence certificates on Linux.

| Change | What to include |
| --- | --- |
| [Research notes](notes/) | State the claim, assumptions, proof, and remaining cases. Update the [primary research handoff](README.md#研究交接) and identify affected conclusions. |
| [Python algorithms](collatz/) or [C++ programs](native/) | Include [small independent comparisons](tests/), boundary cases, and replay commands. Certificate checks must work under `python -O`. |
| [Archived results](results/) | Include generation parameters, read-only verification commands, and coverage. Explain differences when replacing an archive and check them independently where possible. |

Save files as UTF-8 with LF line endings. Keep temporary experiments in `scratch/` and compiled output in `build/`. In your pull request, describe which checks you ran, which you skipped, and how the changes affect the conclusions.

## Finding historical revisions

Early notes refer to short commit IDs from the research repository. The public copy preserves these IDs in the `Research-Revision` field of each corresponding commit message. For example, `git log --oneline --grep="Research-Revision: c78f6fd"` locates the starting point of the [Stage 29 review](notes/review-29.md).
