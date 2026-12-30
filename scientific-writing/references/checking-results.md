# Checking results

## What a check can show

| Check | What it shows |
|---|---|
| Recomputing a p value from t, F, chi-square, r or z | The statistic, degrees of freedom and p agree |
| Rerunning the analysis on the raw data | The numbers can be reproduced from that data |
| Comparing with other studies | Whether the finding fits existing evidence |

None of these proves a finding true. Use "consistent", "reproduced" or "not reproduced", not "proven".

## From the text

```
python3 scripts/check_results.py scan paper.txt
python3 scripts/check_results.py ci 1.42 1.10 1.83 --ratio --p 0.007
python3 scripts/check_results.py grim 3.47 25
```

- `scan` reads statistics written like `t(28) = 2.20, p = .036` and `12/48 (25%)`. It allows for rounding and assumes two-sided t, r and z tests. It misses other layouts and most tables, so check those by hand. "Nothing found" is not a pass.
- `ci` tests whether an estimate, its interval and p agree. Use `--ratio` for odds, risk and hazard ratios. The p value is approximate, and exact or bootstrap intervals may differ for good reason.
- `grim` tests whether a mean is possible for n whole-number values, such as counts or single Likert items. Don't use it on continuous measurements.

Before reporting an inconsistency, look for an explanation: a one-sided test, a corrected p value, a rounded statistic, Welch's degrees of freedom or missing data.

## From raw data

1. Work on a copy. Confirm the row count, units, missing values and exclusions against the methods.
2. Write a script that follows the described analysis exactly. Don't swap in a method you prefer.
3. Compare every reported value with the recomputed one in a table, at the reported precision.
4. Check the test's assumptions. If one fails, report it and show a suitable alternative separately.
5. If a number doesn't match, try reasonable readings of an ambiguous method and say which you tried. Don't keep trying options until one matches and then report only that.
6. Give the author the script so they can rerun it.

Never remove outliers, change exclusions or add tests to improve a result.

## By reading

**Do the numbers agree?** Compare the abstract, text, tables and figures. Check that groups add up to the total, that percentages use the stated denominator, and that units and decimals are consistent.

**Do the claims fit the design?**
- Causal wording needs a design that supports it.
- p > .05 means no clear evidence of an effect, not "no effect". Look at the interval.
- "Significant in A but not in B" doesn't show that A and B differ. That needs a direct test.
- Many tests need a correction or an open statement that they are exploratory.
- Repeated measures, clusters or technical replicates aren't independent samples.
- A small p value doesn't mean a large effect. Ask for effect size and interval.
- Conclusions shouldn't go past the population or conditions studied.

**Is enough reported?** Point to the relevant guideline: CONSORT (trials), PRISMA (systematic reviews), STROBE (observational), ARRIVE (animal), STARD (diagnostic accuracy). See https://www.equator-network.org.
