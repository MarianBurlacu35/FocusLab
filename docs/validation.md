# Transferring first-semester forecasts across degree programmes
**Technical evaluation · 22 December 2026**

## Question
How accurately can first-semester enrolment and completion counts estimate the percentage of modules a student will pass in the second semester?

## Design
The [UCI 697 dataset](https://doi.org/10.24432/C5MC89) contains 4,424 undergraduate records. We excluded 180 rows with a zero denominator in either semester. This leaves 4,244 observations conditional on enrolment in both periods. The response is 100 × second-term passed / enrolled. The inputs are first-term enrolment, passed count and their ratio. Programme ID groups the splits. The target and second-term counts do not enter the predictor.

The earlier benchmark trained on 3,668 rows and tested on 576 rows across four programmes. Its grouped five-fold training CV selected the previous-term baseline by MAE. It scored 13.26 points on that holdout. The extended evaluation reuses this dataset. It provides sensitivity to programme choice, not independent external replication.

Each of 17 folds excludes one programme in full. All methods are fixed in model.py. Ridge standardisation is fitted within each training fold. Predictions are clipped to 0–100. The previous-term baseline copies the first-term ratio. The median baseline uses the training median. Equal-weight programme MAE reduces the influence of large groups.

| Method | Pooled MAE | RMSE | R² | Programme mean MAE | Errors >20 points |
|---|---:|---:|---:|---:|---:|
| Previous term | 10.64 | 19.72 | .709 | 11.88 | 608 |
| Gradient boosting | 11.41 | 20.52 | .685 | 12.88 | 847 |
| Ridge | 13.12 | 19.10 | .727 | 13.64 | 931 |
| Random forest | 13.32 | 19.20 | .724 | 13.90 | 907 |
| Median | 27.81 | 39.32 | −.157 | 30.61 | 1,356 |

## Decision and limitations
The previous-term estimate minimizes MAE. Ridge has lower RMSE, which weighs large errors more heavily. For the previous-term estimate, programme MAE ranges from 3.65 points (9500, n=766) to 20.28 (33, n=12). The latter estimate is especially unstable. 608 of 4,244 absolute errors exceeded 20 points. No method is proposed for admissions, grading or predictions about individual TUIASI students.

One institution, missing personal identifiers and no temporal split limit conclusions about generalisation. There is no estimate of the effect of using the app on grades or learning. Source review, recall and timer interactions are tested as software features.

## Reproduction
See ../validate.py, ../research/predictions.csv, ../research/programme_metrics.csv and ../research/validation.csv. Predictions align with the filtered source order. The test suite verifies all 85 programme-method rows and recalculates metrics. Browser smoke testing covered uploading practice.pdf, viewing the concept graph, submitting a quiz, preventing repeat logging and displaying the dashboard.

## Proposed pilot · not conducted
Invite 6–10 volunteers from two disciplines after obtaining applicable approvals and consent. Use equivalent short texts A and B. Counterbalance order and tool condition. Allocate 12 minutes per reading session, one with the studio and one with standard reading. Collect the planned and actual duration and a separate five-item transfer test 48 hours later. Do not reuse the app’s cloze questions. Have participants flag misleading prompts and record task completion. Compare paired absolute planning errors and paired delayed scores. Report individual differences, missing observations and sample size. Treat findings as feasibility evidence. Use pseudonymous codes, avoid collecting source documents and delete pilot records after the agreed retention period.
