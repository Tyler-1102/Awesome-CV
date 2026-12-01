"""Additional exploratory analysis of the preserved 2024 KF survey.

Read-only source workbook; unweighted respondent counts and associations.
Information interest is not program participation or willingness to participate.
"""
from pathlib import Path
import hashlib
import json
import math

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "survey_2024_deeper"
OUT.mkdir(exist_ok=True)
SOURCE = ROOT / "raw/15147090.xlsx"
s = pd.read_excel(SOURCE, sheet_name="DATA")
assert len(s) == 5000 and s.IDX.nunique() == 5000
for c in ["SQ1", "SQ2", "SQ3", "A4", "A8", "A9", "A15", "DQ3", "DQ2_5", "DQ2_4", "A18_3"]:
    assert s[c].notna().all(), c
for prefix, last in [("A12_", 17), ("A12_1R_", 17), ("A13_", 7), ("A14_", 10)]:
    for i in range(1, last + 1):
        assert s[f"{prefix}{i}"].dropna().eq(i).all(), (prefix, i)

s["info"] = s.A14_4.eq(4) | s.A14_5.eq(5)
s["contest"] = s.A14_4.eq(4)
s["intern"] = s.A14_5.eq(5)
s["aware"] = s.A4.ge(3)
s["important"] = s.A15.ge(4)
s["culture"] = s.A14_6.eq(6)
s["exposed"] = s[[f"A12_{i}" for i in range(1, 17)]].notna().any(axis=1)
assert not (s.exposed & s.A12_17.eq(17)).any()
assert (s.exposed | s.A12_17.eq(17)).all()
s["foreign_mid"] = s.DQ2_5.eq(3)
s["foreign_high"] = s.DQ2_5.ge(4)
s["young"] = s.SQ2.le(2)
s["ai_priority"] = s.A18_3.eq(1)


def output(frame, name):
    frame.to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8-sig")
    return frame.to_dict("records")


def rate(mask, outcome):
    n = int(mask.sum())
    k = int((mask & outcome).sum())
    p = k / n
    z = 1.959963984540054
    divisor = 1 + z*z/n
    center = (p + z*z/(2*n)) / divisor
    radius = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / divisor
    return {"n": n, "k": k, "rate": p, "wilson_95_low": center-radius, "wilson_95_high": center+radius}


def fit_logit(y, x):
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    assert np.linalg.matrix_rank(x) == x.shape[1]
    b = np.zeros(x.shape[1])
    def ll(b):
        eta = x @ b
        return np.sum(y*eta - np.logaddexp(0, eta))
    for iteration in range(100):
        p = 1/(1+np.exp(-np.clip(x @ b, -35, 35)))
        h = x.T @ ((p*(1-p))[:, None] * x)
        score = x.T @ (y-p)
        step = np.linalg.solve(h, score)
        f = 1.
        while ll(b+f*step) < ll(b)-1e-10:
            f /= 2
            assert f > 1e-10
        b += f*step
        if np.max(np.abs(f*step)) < 1e-9:
            break
    else:
        raise ValueError("Logistic regression did not converge")
    p = 1/(1+np.exp(-np.clip(x @ b, -35, 35)))
    score = float(np.max(np.abs(x.T @ (y-p))))
    assert score < 1e-6
    se = np.sqrt(np.diag(np.linalg.inv(x.T @ ((p*(1-p))[:, None] * x))))
    return b, se, {"n": len(y), "parameters": x.shape[1], "iterations": iteration+1, "max_abs_score": score}


def regression(outcome, predictors, categorical, frame=s):
    x = pd.concat([frame[predictors], pd.get_dummies(frame[categorical].astype(str), drop_first=True, dtype=float)], axis=1).astype(float)
    x.insert(0, "intercept", 1.)
    b, se, diagnostics = fit_logit(frame[outcome], x)
    records = []
    for i, name in enumerate(x.columns):
        records.append({"variable": name, "coefficient": b[i], "se": se[i], "OR": math.exp(b[i]), "CI95_low": math.exp(b[i]-1.96*se[i]), "CI95_high": math.exp(b[i]+1.96*se[i]), "p": math.erfc(abs(b[i]/se[i])/math.sqrt(2))})
    return pd.DataFrame(records), diagnostics


results = {"source": str(SOURCE), "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(), "n": len(s), "weighting": "none; workbook contains no weight column", "scope": "Exploratory associations, no causal or participation-effect claims"}

# 1. Knowing the term and having encountered related information are different.
rows = []
for aware, label in [(False, "공공외교 비인지"), (True, "공공외교 인지")]:
    mask = s.aware.eq(aware)
    rows.append({"집단": label, **rate(mask, s.exposed), "참여정보관심수": int((mask & s['info']).sum()), "관련정보접촉_참여정보관심_동시": int((mask & s.exposed & s['info']).sum())})
results["term_and_exposure"] = output(pd.DataFrame(rows), "01_term_and_exposure")
results["unaware_among_interested"] = rate(s['info'], ~s.aware)

# 2. Foreign-cultural-content enjoyment vs information interest.
rows = []
for label, mask in [("비동의(1~2)", s.DQ2_5.le(2)), ("보통(3)", s.DQ2_5.eq(3)), ("동의(4~5)", s.DQ2_5.ge(4))]:
    rows.append({"해외문화콘텐츠향유": label, **rate(mask, s['info']), "공모정보관심수": int((mask & s.contest).sum()), "국제교류지원정보관심수": int((mask & s.intern).sum())})
results["foreign_culture"] = output(pd.DataFrame(rows), "02_foreign_culture_interest")
rows = []
for age, t in s.groupby("SQ2"):
    for label, mask in [("비동의", t.DQ2_5.le(2)), ("동의", t.DQ2_5.ge(4))]:
        rows.append({"연령코드": int(age), "집단": label, "n": int(mask.sum()), "k": int(t.loc[mask, 'info'].sum()), "rate": float(t.loc[mask, 'info'].mean())})
results["foreign_culture_by_age"] = output(pd.DataFrame(rows), "03_foreign_culture_by_age")

# Models compare high/mid to low, retaining the neutral group in all models.
models = {}
specs = [
    ("foreign_demo", "info", ["foreign_mid", "foreign_high"], ["SQ1", "SQ2", "SQ3", "DQ3"]),
    ("foreign_full", "info", ["foreign_mid", "foreign_high", "aware", "important", "culture"], ["SQ1", "SQ2", "SQ3", "DQ3"]),
    ("foreign_travel", "info", ["foreign_mid", "foreign_high", "aware", "important", "culture"], ["SQ1", "SQ2", "SQ3", "DQ3", "DQ2_4"]),
    ("foreign_contest", "contest", ["foreign_mid", "foreign_high", "aware", "important", "culture"], ["SQ1", "SQ2", "SQ3", "DQ3"]),
    ("foreign_intern", "intern", ["foreign_mid", "foreign_high", "aware", "important", "culture"], ["SQ1", "SQ2", "SQ3", "DQ3"]),
]
for name, outcome, predictors, categorical in specs:
    co, diagnostics = regression(outcome, predictors, categorical)
    output(co, name)
    models[name] = {"outcome": outcome, "predictors": predictors, "categorical_controls": categorical, "diagnostics": diagnostics, "foreign_high": co[co.variable.eq("foreign_high")].iloc[0].to_dict()}
results["models"] = models

# 3. Preferred everyday information channels within interested respondents.
# DQ1 slots contain up to three ranked/selected codes, not one column per medium.
slots = ["DQ1_1", "DQ1_2", "DQ1_3"]
assert not s[slots].apply(lambda r: r.dropna().duplicated().any(), axis=1).any()
channel_names = {1: "TV·라디오", 2: "신문·잡지", 3: "인터넷 포털·인터넷 신문", 4: "인터넷 커뮤니티", 5: "페이스북", 6: "인스타그램", 7: "X", 8: "유튜브", 9: "틱톡·숏츠 등 숏폼", 10: "기타"}
rows = []
for label, mask in [("19~39세", s['info'] & s.young), ("40~69세", s['info'] & ~s.young)]:
    for code, medium in channel_names.items():
        rows.append({"연령": label, "매체": medium, **rate(mask, s[slots].eq(code).any(axis=1))})
results["channels"] = output(pd.DataFrame(rows), "04_interested_audience_channels")

# 4. Preferred digital/innovative-ecosystem policy item, conditional on question.
# This is one of four tasks under goal 3, not an overall ranking of all diplomacy.
rows = []
for age, mask in [("19~39세", s.SQ2.le(2)), ("40~49세", s.SQ2.eq(3)), ("50~59세", s.SQ2.eq(4)), ("60~69세", s.SQ2.eq(5))]:
    rows.append({"연령": age, **rate(mask, s.ai_priority)})
results["ai_priority"] = output(pd.DataFrame(rows), "05_ai_priority_age")
ai_frame = s[s.SQ2.le(2) | s.SQ2.eq(5)].copy()
ai_frame["sixties"] = ai_frame.SQ2.eq(5)
co, diag = regression("ai_priority", ["sixties", "aware", "important"], ["SQ1", "SQ3", "DQ3"], frame=ai_frame)
output(co, "ai_age_adjusted")
results["ai_age_adjusted"] = {"diagnostics": diag, "sixties": co[co.variable.eq("sixties")].iloc[0].to_dict()}

# Additional checks retained transparently; not automatically selected as findings.
transition = pd.crosstab(s.A4, s.A8)
output(transition.rename_axis("설명전A4").reset_index(), "06_awareness_before_after")
results["awareness_transition"] = {"before_aware": int(s.aware.sum()), "after_aware": int(s.A8.ge(3).sum()), "unaware_to_aware": int((~s.aware & s.A8.ge(3)).sum()), "aware_to_unaware": int((s.aware & s.A8.lt(3)).sum())}
rows = []
for i, label in [(5, "KOREANA"), (8, "청년·차세대 교류"), (11, "K-POP·K-drama"), (13, "메타버스"), (14, "인턴십·자매결연")]:
    rows.append({"item": label, **rate(s[f"A12_{i}"].eq(i), s[f"A12_1R_{i}"].eq(i))})
results["content_recognition_checks"] = output(pd.DataFrame(rows), "07_content_recognition_checks")

# Holm corrections across the six displayed high-vs-low and age model contrasts.
tests = [(name, info["foreign_high"]) for name, info in models.items()]
tests.append(("ai_age_adjusted", results["ai_age_adjusted"]["sixties"]))
previous = 0.
for rank, (name, rec) in enumerate(sorted(tests, key=lambda x: x[1]["p"])):
    previous = max(previous, min(1., (len(tests)-rank)*rec["p"]))
    rec["Holm_p_6_contrasts"] = previous
results["multiplicity_note"] = "Six specified model contrasts corrected; initial exploration also examined other topics. This is not a preregistered confirmatory analysis."

# Independent checks using native sums, separate from groupby calculations.
assert sum(row["n"] for row in results["foreign_culture"]) == 5000
assert sum(row["k"] for row in results["foreign_culture"]) == int(s['info'].sum()) == 1935
for row in results["term_and_exposure"]:
    assert row["k"] <= row["n"]
for row in results["channels"]:
    assert 0 <= row["k"] <= row["n"]
for row in results["ai_priority"]:
    assert 0 <= row["k"] <= row["n"]

(OUT / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
for key in ["term_and_exposure", "unaware_among_interested", "foreign_culture", "models", "ai_priority", "ai_age_adjusted", "awareness_transition", "content_recognition_checks"]:
    print(key, json.dumps(results[key], ensure_ascii=False))
print("CHANNELS", json.dumps([r for r in results["channels"] if r["매체"] in [channel_names[i] for i in [1,3,4,6,8]]], ensure_ascii=False))
