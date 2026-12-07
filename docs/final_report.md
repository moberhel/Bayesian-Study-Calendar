# Bayesian Study Planner

**Final Project Report**

Repository: https://github.com/moberhel/Bayesian-Study-Calendar

## 1. Project Overview

The Bayesian Study Planner is a decision-theoretic scheduling application. It accepts concept
difficulty, quiz results, time until an exam, and current stress. It computes posterior mastery and
exam/outcome probabilities with exact Bayesian inference, evaluates four daily actions, and chooses
the action with the highest expected utility.

The project implements a ten-variable Bayesian network, variable-elimination inference, exact
brute-force validation, a greedy daily planning loop, a toy student simulator, an offline ICS
backend, a Google Calendar backend, and a command-line interface.

## 2. Scope and Completed Features

The original project scope was a Bayesian-network study scheduler that adapts to student evidence
and writes study/rest events to a calendar. All planned core features are complete:

1. A ten-variable network with observed concept difficulty, quiz, days-left, and stress evidence.
2. Exact variable-elimination inference and normalized posterior distributions.
3. Four decision alternatives: Intense5h, Moderate3h, Light1h, and Rest.
4. Utility maximization using expected exam score and high-future-stress cost.
5. A one-day-at-a-time replanning loop that responds to changing evidence.
6. Offline `.ics` calendar creation, conflict avoidance, and rest-day replacement.
7. Custom concept names and exam names through the CLI.
8. Google Calendar integration and OAuth setup in the README.
9. Four demonstration scenarios and captured outputs.
10. Automated tests for the model, inference, decisions, simulation, CLI, and calendar backends.

Features not required for the local core implementation are identified in the limitations:
real longitudinal training data and a live Google account test.

## 3. Bayesian Network and Inference

The network variables are:

- Concept difficulty: Diff1, Diff2, Diff3
- Latent mastery
- Practice quiz
- Days left
- Current stress
- Decision action
- Exam grade
- Future stress

The network uses the parent structure
`Diff1/Diff2/Diff3 -> Mastery -> Quiz`, with `Mastery`, `Action`, and `DaysLeft` influencing
`Grade`, and `Stress`, `Action`, `DaysLeft`, and `Mastery` influencing `FutureStress`. The Action
node has no parents and is intervention-set rather than inferred.

For each action `a`, the system computes:

`P(Grade | evidence, Action=a)`
and
`P(FutureStress | evidence, Action=a)`

using factor-based variable elimination. It then evaluates:

`U(a) = E[exam score] - 30 * P(FutureStress=High)`

and selects the action maximizing utility. CPT values are handcrafted and documented in
`docs/model_parameters.md`.

## 4. Implementation and File Structure

The main source areas are:

- `src/study_planner/model.py`: variables, network structure, and CPT construction.
- `src/study_planner/inference.py`: factor implementation, variable elimination, and brute-force checker.
- `src/study_planner/decision.py`: utility and expected-utility decision making.
- `src/study_planner/simulation.py`: toy daily simulator and planning loop.
- `src/study_planner/scenarios.py`: demonstration students and dates.
- `src/study_planner/cli.py`: demo and personal-plan commands.
- `src/study_planner/calendars/`: scheduling, ICS export, and Google Calendar integration.
- `tests/`: unit and integration tests.
- `docs/`: network visualization and model parameter documentation.
- `examples/`: captured output and sample `.ics` calendars.

## 5. Testing

Testing is automated with pytest. The following command is used to verify all behavior:

```bash
pip install -e ".[dev]"
pytest -q
```

Test coverage is grouped by component:

| Area | Test cases and data | Criterion |
|---|---|---|
| CPT/model | Every CPT row sums to one; shapes match parents; topological order; ten-variable limit; study gains do not decrease high-grade probability | 18 model/inference/decision tests |
| Exact inference | Empty evidence and multiple evidence combinations; targets Grade, FutureStress, Mastery, and Quiz | Variable-elimination result matches brute-force enumeration within floating-point tolerance |
| Posteriors | Evidence distributions and joint-to-marginal behavior | Each table is normalized and marginal sums match |
| Decisions | Every difficulty combination; quiz/days/stress combinations; stress-weight sweep; burnt-out and unprepared boundary cases | Chosen action is argmax; stress and difficulty invariants hold |
| Simulation | Day boundaries, quiz thresholds, full plan length, deterministic plans | Boundary values and exact plan lengths/actions match |
| Calendar | Existing Lecture/Job commitments, 17:00–21:00 window, invalid windows, split blocks, idempotent replacement, rest events | No overlap, exact total duration, user events remain, valid ICS export |
| CLI | Downloads output, custom names and availability, invalid windows, duplicate names, Linux/Windows Downloads paths | Valid files and arguments; invalid input exits with status 2 |
| Google mock | Timed and all-day API events, inserts, deletions, timezone conversion | Mock request bodies and timezone values match expected API calls |

The final test run was performed in the repository virtual environment:

```text
42 passed in 1.99s
```

The demo was also run successfully and produced four `.ics` calendars for the struggling, advanced,
mixed, and anxious-advanced scenarios. Captured output is available in
`examples/demo_output.txt`.

## 6. Results

### Difficulty sweep

For one fixed day (Some days left, Quiz=OK, Stress=Low), increasing concept difficulty increased
the posterior probability of low mastery:

| Hard concepts | P(Mastery=Low) | Selected action |
|---:|---:|---|
| 0 | 0.08 | Moderate3h |
| 1 | 0.14 | Moderate3h |
| 2 | 0.29 | Intense5h |
| 3 | 0.46 | Intense5h |

### Dynamic plans

The eight-day plans were:

| Student | I = Intense5h, M = Moderate3h, R = Rest | Study hours |
|---|---|---:|
| Struggling | I I R I R I I R | 25 |
| Advanced | R R R R R R M M | 6 |
| Mixed | M M M R M M M R | 18 |
| Anxious advanced | R M R M M M R M | 15 |

The difficult, poorly prepared student received the most scheduled study, while the high-mastery,
good-quiz student received only two final moderate sessions and six rest periods.

## 7. Discussion

The results are generally consistent with course concepts and with the utility model. Exact
inference combines concept difficulty and quiz evidence into a posterior mastery distribution.
Variable action evidence allows the expected grade and future stress for each action to be queried
before the daily action is chosen.

The transition from Moderate3h to Intense5h as difficulty increases is expected because the posterior
probability of low mastery rises. The same model makes rest attractive for an advanced student
because high base mastery gives diminishing marginal grade improvement and study may add stress.
This is a design feature of the handcrafted utility, not a random result.

The strongest unusual-looking behavior is a planning pattern that can include consecutive intense
days or several rest days. This occurs because the model is greedy: each day optimizes only the
current action and does not impose cross-day constraints. In a real system it could be improved
with constraints or receding-horizon optimization.

The lambda sweep shows the stress-cost parameter changes the decision: lambda values 0–30 select
Intense5h, while 45–60 select Moderate3h for the same difficult-student evidence. This demonstrates
that the stress penalty is materially part of the decision.

## 8. Limitations and Improvements

The CPTs are handcrafted rather than fit to real students, so the numerical probabilities and plans
should not be interpreted as clinical or educational predictions. The simulator is intentionally
toy behavior and is not empirically validated. The demo is evidence of model logic and system
integration, not measured student performance.

Recommended improvements are:

- Estimate CPT parameters from de-identified longitudinal quiz, stress, and grade data.
- Use train/validation splits or cross-validation to tune lambda and CPT constants.
- Add schedule constraints for recovery, maximum consecutive intense days, and minimum review.
- Optimize across the remaining days instead of choosing a one-day greedy action.
- Add forgetting, fatigue accumulation, concept-specific scheduling, and confidence intervals.
- Run a live Google Calendar authorization and scheduling smoke test.
- Replace or supplement the toy simulator with real user feedback and outcome tracking.

## 9. Project and Bug Status

**Project status: complete and testable for the final-project scope.**

No confirmed blocking software defects remain. Known remaining work is limited to live Google
account verification, real-world parameter calibration, and production schedule constraints.
Offline `.ics` behavior, CLI behavior, exact inference, decision logic, simulation, and mocked Google
Calendar request construction are complete and covered by tests.

## 10. Reproduction

```bash
git clone https://github.com/moberhel/Bayesian-Study-Calendar.git
cd Bayesian-Study-Calendar
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
study-planner demo
```

The demo writes `.ics` calendars to the current user's Downloads folder. To select another output
directory:

```bash
study-planner demo --out C:\path\to\output
```
