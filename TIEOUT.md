# Tie-out: September 2026 update

Claude's own tie-out, November 3, 2026. Numbers come from
`scripts/tieout_september.py`, which re-derives Structural Loss from the raw
county panel and cross-checks against series pulled fresh from the BLS and
Census APIs. Words were checked by hand against the source named in each row.
Verdicts: supported / partly / not / could not check.

The post draft does not exist yet, so this checks the six beats agreed on
November 2 and 3 and the four charts.

## Numbers

| Beat | Claim | Check | Result | Verdict |
|---|---|---|---|---|
| 1 | Sep 2026: 1,132 of 3,214 counties in SL (35.2%) | Re-derived from raw panel, strict < -10% | 1,132 of 3,214; classified file agrees | supported |
| 1 | Sep 2025: 1,091 of 3,207 (34.0%) | Same | 1,091 of 3,207 | supported |
| 1 | Up 40 on the same counties (129 entered, 89 left) | 3,207 common counties | 129, 89, net 40 (1,091 to 1,131) | supported |
| 1 | 7 counties in Sep 2026 only | Universe diff | 22051, 22071, 22075, 22087, 22089, 22095, 22103 (Katrina parishes); none in Sep 2025 only | supported |
| 1 | Third-highest September; 2022 36.2%, 2021 35.5% | All Septembers 2010 to 2026 | Rank 3 | supported |
| 1 | Chart bar values 2012 to 2026 | Recomputed | All 15 match the chart labels | supported |
| 2 | Michigan: 20 entered, 0 left | Common counties | 20, 0 | supported |
| 2 | 53 of 83 in SL, up from 33 | Same | 53, 33, 83 | supported |
| 2 | Next: MN +10, OK +9, TN +9 | Net by state | MI 20, MN 10, OK 9, TN 9, IA 7 | supported |
| 3 | MI labor force -4.7% (5,029,694 to 4,791,578) | Published `LAUST260000000000006`, fresh API | -4.734% | supported |
| 3 | Largest drop of any state | All 50 states + DC, fresh API | MI -4.7%, AZ -4.0%, VT -2.9% | supported |
| 3 | U.S. -0.5% | `LNU01000000` | -0.5% | supported |
| 3 | Neighbors fell 0.3% to 1.5%; WI rose | OH -1.2, IL -1.4, MN -1.5, IN -0.3, WI +2.6 | Within range | supported. Findings doc had AZ -4.1% and OH -1.3%; published series give -4.0% and -1.2%. Findings doc corrected. |
| 3 | 19 of 20 fell faster than the state | Entrant yoy vs state yoy | 19 of 20 | supported |
| 3 | None crossed on the 20-year base change alone | Sep 2025 level vs Sep 2006 base | 0 | supported |
| 3 | County sums match the state | 83 counties summed | 4,791,575 vs 4,791,578 (rounding) | supported |
| 3 | County values match BLS | Muskegon, Calhoun, Jackson, Berrien via API | Exact match, both months | supported |
| 4 | Six Detroit metro counties +0.6% | Panel | +0.6% | supported |
| 4 | Six counties are the Detroit-Warren-Dearborn MSA | Six-county sum vs published MSA series `LAUMT261982000000006` | 2,162,043 vs 2,162,044; 2,174,275 vs 2,174,276 | supported |
| 4 | Other 77 counties -8.7% (2,867,647 to 2,617,300) | Panel | Same | supported |
| 4 | Rest of state -3.6% Jan, -6.6% Apr, -8.7% Sep | Panel, same month yoy | Same | supported |
| 4 | Median county -8.6% | Panel | -8.6% | supported |
| 5 | Payroll jobs +0.04%, manufacturing -0.3% (Sep yoy, SA) | Cache vs fresh API | +0.04%, -0.27% both | supported |
| 5 | Chart: employed residents -4.5%, jobs +0.2% since Jan 2025, SA (chart switched from labor force Nov 3) | Cache `LASST260000000000005` and CES | -4.55%, +0.22% | supported; fresh API Nov 3: 4,803,978 to 4,585,469 (-4.55%), Oct 2025 missing, matches cache |
| 5 | Chart: no labor force estimate Oct 2025 | Cache | Missing in LAUS SA, present in CES | supported |
| 5 | MI participation 60.8% to 58.5% (Sep yoy, SA) | Fresh API `LASST260000000000008` | 60.8, 58.5 | supported |
| 5 | CPS Jan-Sep avg: 16+ population 8.23M to 8.24M; participation 61.4% to 58.2% | `scripts/cps_michigan.py`, Census CPS API | Same | supported (own computation; small sample) |
| 5 | CPS age mix -1.3 points, within age -1.9 points | Same | Same | supported as computed; rough given sample |
| 5 | CPS prime age outside Wayne, Oakland, Macomb, Livingston: 85.8% to 83.3% | Same; St. Clair and Lapeer have 0 identified records | Same | supported as computed; lower confidence |
| 5 | CPS sample about 1,570 people a month in 2026 (1,670 in 2025, 1,800 in 2024) | Same | 1,568.6; 1,667.4; 1,804.9 | supported |
| 5 | Census estimates: Michigan prime-age (25-54) population +0.6% in each of 2024 and 2025; 65+ share of adults up about 0.6 points a year since 2020 | `data/popest/cc-est2025-alldata-26.csv` | +0.59%, +0.57%; 20 entrants 29.3% to 29.9%, Detroit 6 24.7% to 25.3%, rest 26.3% to 26.8% | supported |
| 5 | Aging lowers the labor force roughly 0.5% to 1% a year | 0.6 points of adults moving from groups with about 60% to 85% participation to one with about 15% | Arithmetic estimate, about 0.4 points of participation, about 0.7% of the labor force | supported as an estimate; say "roughly" |
| 3 | Chart 5 (neighbors): MI -4.7, US -0.5, MN -1.5, IL -1.4, OH -1.2, IN -0.3, WI +2.6 | Cache vs own fresh API pull (section 4 of tieout script) and first independent tie-out | Same | supported |
| 4 | Chart 6 (Detroit vs rest), monthly 2026: rest -3.6, -4.1, -4.9, -6.6, -7.1, -7.9, -7.2, -7.0, -8.7; Detroit -0.2 to +2.3, Sep +0.6 | County panel, full monthly index | Jan, Apr, Sep match both earlier checks; other months from the same panel | supported; Feb, Mar, May to Aug not independently checked |
| 4 | Draft said the drop "grew through the year" | Monthly series eased in Jul and Aug | Reworded Nov 3 | fixed |
| 4 | Chart 8 (rest of MI vs rest of OH), monthly 2026: OH -1.5, -0.9, -1.4, -1.5, -1.8, -1.3, -1.7, -1.4, -1.4 (82 counties); MI as chart 6 (77 counties) | County panel + OMB 2023 lists; other 82 Ohio counties = `LAUBS390000000000006` (4,744,759 vs 4,744,760); Cleveland 6-county sum = `LAUMT391741000000006` (1,108,906) | Same; OH monthly series matches the third independent tie-out | supported (replaced the 500k+ grouping chart Nov 3, per Eric) |
| 4 | Metro sentence, Sep yoy: Grand Rapids -8.8, Lansing -10.2, Kalamazoo -9.2, Flint -8.7, Ann Arbor -8.4; Ohio's six 500k+ metros -0.5 to -2.3 | County sums, OMB 2023 lists | Same as third independent tie-out | supported |
| 5 | Chart 7 (participation): MI 61.8 (Jan 2024) to 58.5; OH 61.2; US 61.8; Oct 2025 missing for all three | Cache; Sep values match fresh API | Same | supported |
| 5 | CPS prime age (25-54) statewide 84.6% to 82.5%, "close to the margin of error" | `scripts/cps_prime_age_error.py`: household bootstrap SE 1.0 (z 2.15); with assumed design effect 1.5 to 2.0, z 1.75 to 1.5 | Same | supported as worded; not independently checked |
| 6 | Canada share Jan to Aug 2026: MI exports 38.8%, US 14.3%; MI imports 25.5%, US 11.2% | Cache, all 8 months present | Same | supported |
| 6 | Trade cache matches Census | Aug 2026 MI exports and imports to Canada, fresh API | Exact match | supported |

## Words

| Where | Text | Source | Verdict |
|---|---|---|---|
| Beat 4 | BLS estimates the Detroit metro and the rest of Michigan with separate models | LAUS technical note: Detroit-Warren-Dearborn "and their respective balances of state are produced using a similar model-based approach" | supported |
| Beat 5 | BLS re-estimates the 2026 state figures in early 2027 | Technical note: "In most years, historical data for the most recent five years are revised near the beginning of each calendar year" | supported with "usually" (fixed in findings Nov 3) |
| Chart 1 | "Structural labor force loss, every September since 2012"; "Share of U.S. counties and Puerto Rico municipios ... more than 10% below the same month 20 years earlier" (relabeled Nov 3) | Method (strict < -10%); universe includes 78 PR municipios | supported |
| Chart 2 | "Michigan: 20 counties fell into structural loss in a year"; "53 of 83 are now in structural loss, up from 33" | Numbers above | supported |
| Chart 2 | Labels Muskegon, Berrien, Calhoun, Jackson | Four largest entrants by labor force | supported |
| Chart 3 | "Fewer Michiganders are working, but payroll jobs are not falling" (retitled Nov 3) | Employed residents -4.5%, payroll +0.2% since Jan 2025 | supported; 2026 values are model estimates, usually revised early 2027 |
| Chart 3 | "Employed residents counts people living in Michigan who have a job. Payroll jobs count nonfarm jobs at Michigan employers." ("nonfarm" added Nov 3) | DATASETS.md, CES and LAUS sections | supported |
| Chart 4 | "Michigan trades with Canada far more than the nation does" | Shares are 38.8% vs 14.3%; in dollars the U.S. trades far more with Canada than Michigan does | fixed Nov 3: title now "Canada is a far bigger share of Michigan's trade than the nation's" | 

## Flags for Eric

1. **Two Michigan labor force drops.** Beat 3 uses the unadjusted series, Sep to Sep: -4.7%, matching the county data. Chart 3 uses the seasonally adjusted series from Jan 2025: -4.9%. On the seasonally adjusted series, Sep to Sep is -3.6%. BLS smooths the adjusted state series, and the two do not move in step. Each number is right for its series; the post should name which one it is using. Recorded in the findings doc Nov 3.
2. **Chart 4 title**: fixed Nov 3.
3. **Revision wording**: fixed Nov 3.

## Independent tie-out (fresh agent, November 3, 2026)

Given the sources, DATASETS.md and the four chart PNGs only. Pulled LAUS flat
files, the BLS API and the Census API again and recomputed with its own code.

- Numbers: no differences. Every number on the four charts matches, as do
  the beat figures it recomputed (national counts, Michigan counts, state
  ranks, Detroit and rest-of-state changes, CES, Canada shares).
- It confirmed the Detroit MSA county list (six-county sum matches the BLS
  MSA series), the separate-model wording, and the five-year revision.
- Could not check: map colors by geometry (checked by eye only); OMB
  delineation files not downloaded.
- Wording flags: Chart 4 title (already fixed); Chart 1 says "U.S. counties"
  but includes 78 Puerto Rico municipios (38 in SL; without PR, Sep 2026 is
  34.9%); Chart 3 states a model estimate as fact; Chart 2 "fell" may read as
  20 separate local events.
- Method flags, fixed in DATASETS.md Nov 3: balance-of-Michigan series and
  substate model areas added; classification on unrounded values stated;
  revision timing and five-year window stated; Puerto Rico in the universe
  stated.
- Other: Sep 2025 vs Sep 2026 raw difference is +41; +40 on the common
  universe (St. John the Baptist, a returning Katrina parish, is in SL).
  Only 7 of the 20 Michigan entrants fell more than the balance of Michigan
  (-8.7%); 13 fell less.

## Second independent tie-out (fresh agent, November 3, 2026): jobs chart and CPS

- Jobs chart: every value, the line shapes and the October 2025 gap match a
  fresh pull. Wording flags: subtitle omits "nonfarm"; no preliminary note;
  "not falling" is right at the endpoint ("holding steady" is a little more
  exact). No implied cause.
- Fair comparison: a fair side-by-side (the two employment measures BLS
  publishes for states), not like-for-like (residence vs place of work,
  people vs jobs). CES is an input to the LAUS model.
- CPS: statewide and age-group values match `scripts/cps_michigan.py`
  (participation 61.37 to 58.16; shift-share -1.31 / -1.92; prime age
  85.8 to 83.3 outside the Detroit group, 83.0 to 81.5 inside).
- Not supported: the prime-age drop outside Detroit is inside the 95% margin
  of error (SE about 1.3 to 1.9 points); Detroit vs rest cannot be told
  apart; the age-mix split is likely sample noise. DATASETS.md CPS section
  updated to say so.
- Its claim that DATASETS mislabels LAUS units: not a difference. The API
  returns persons; `scripts/fetch_sources.py` divides by 1,000, so the cache
  is in thousands as DATASETS says.
- Its leading-zero bug check: `scripts/cps_michigan.py` converts county codes
  to numbers before matching, so Macomb and Livingston are included (its
  corrected values equal ours).

## Third independent tie-out (fresh agent, November 3, 2026): charts 5 to 8 and the prime-age sentence

- Numbers: no differences. Neighbors chart (all seven values; Michigan last
  of 50 states, DC and PR, next Arizona -4.05%); Detroit vs rest by month
  (six-county sum within 2 people of the MSA series, 77-county sum within 7
  of the balance-of-Michigan series, every month); participation (end
  values, shapes, October 2025 gap for all three); Michigan vs Ohio outside
  500k+ metros (metro lists confirmed with Vintage 2025 totals, county
  counts 72 and 59, every month).
- Prime-age sentence: 84.60% to 82.45%; SE 1.01 (household clustering), 1.24
  and 1.43 at design effects 1.5 and 2.0. "Close to the margin of error" is
  fair; "within" would overstate.
- Could not check: CPS design effect (assumed); chart positions by eye only.
- Wording flags: (1) chart 8's "outside the big metros" framing suggests a
  small-place story, but Grand Rapids fell 8.8% (confirmed: Lansing -10.2%,
  Flint -8.7%, Kalamazoo -9.2%, Ann Arbor -8.4%; Ohio's six big metros -0.5%
  to -2.3%); (2) chart 6 split reflects two BLS model areas, not independent
  measurements; (3) "neighbors" includes water-border states (minor); (4)
  "more than any other state" rests on a 0.7-point lead over Arizona and
  preliminary data.
- DATASETS.md fixed Nov 3: population vintage for the 500k+ grouping named,
  CPS link softened to "close to", statewide prime-age error added.
- Nov 3: revision caveat added to the "largest drop of any state" sentence ("so far", Arizona at 4.0%, preliminary, early-2027 revision), per Eric.

## Scope change (Nov 3, 2026)

The post is now a short national update (`posts/labor-force-september-2026/`). Rows for charts 2 to 8, beat 5 and the trade chart record checks on the dropped Michigan draft. Rows still used by the post: beat 1 (national counts, Septembers chart), the Michigan net-entrant count and state ranks, and the employed residents vs payroll jobs figures (MI -3.6% vs +0.0%, Sep 2026 SA; see docs/SEPTEMBER-FINDINGS.md). The CT, AZ, MN examples come from `scripts/employed_vs_payroll.py` and have not been independently checked.
- Nov 3: new chart `sep26-09-septembers-bands.png` and section "The other five bands" (per Eric). Values from `data/classified.parquet`, every September 2012 to 2026: 20%+ growth (Superstars + Hyper-Growth) 374 of 3,214 (11.64%) in 2026, lowest of the 15, vs 983 (30.58%) in 2012; negative change (Structural Loss + At-risk) 1,937 (60.27%) in 2026, 1,960 (60.98%) in 2021 and 2022, 976 (30.37%) in 2012. Panel end values in the alt text match the chart. Own check only; not independently checked.
- Nov 3: survey-quality section (per Eric; payroll survey dropped from the post). `scripts/cps_quality.py`: CPS response rate `LNU09300000` Sep 2013 89.8%, Sep 2026 65.7%, Oct 2025 missing. QCEW vs LAUS employed (NSA), 2026 Q1 vs 2025 Q1, gap <= -2 points: CT -2.79, VT -2.67, MI -2.64, ID -2.36 (UT -2.00, just above); MI employed -2.07%, QCEW +0.57% (matches the Michigan area file: Jan +0.92, Feb +0.51, Mar +0.29). Mean absolute state gap 1.10 in 2026 Q1; 0.49 to 0.85 in 2015 to 2019; 1.08 to 1.38 in 2021 Q3 to 2023 Q1 (2021 Q2 2.50); 0.70 to 0.82 in 2024 and 2025. Bug caught in own check: a quarter-shift from the dropped Q4 2025 gave wrong one-year changes in the first run; fixed by matching on year and quarter. Own check only; not independently checked.
- The CT, AZ, MN payroll-gap examples are no longer in the post.
- Nov 3: payroll survey added for Apr to Sep 2026 (per Eric). `scripts/cps_quality.py` monthly comparison, NSA: states with employed residents trailing jobs by 2+ points: Sep 2025 0 (QCEW); Jan to Mar 2026 7, 4, 6 (QCEW); Apr to Sep 2026 12, 7, 18, 17, 15, 14 (CES); prior high 18 in Aug 2021 (QCEW). Michigan Sep 2026: employed -4.96%, CES +0.03%, gap -4.99, largest of 51. CES vs QCEW mean absolute difference across states: 0.07 to 0.46 per month, 2015 to Mar 2026. Chart `sep26-11-state-gaps.png` from `scripts/chart_state_gaps.py`. Before 2020, no month above 4 in either direction. Own check only; not independently checked.
- Superseded: the "four states in January to March" (quarterly) sentence and Michigan's -2.1% vs +0.6% are no longer in the post.

## Fourth independent tie-out (Nov 3, 2026): labor-force-september-2026

Fresh agent, raw data pulled again (LAUS la.data.64.County posted Oct 28, 2026; BLS API state LAUST..05 and SMU..01; QCEW industry/10 files 2014 Q1 to 2026 Q1), own code, no access to scripts, data, outputs, docs or this file.

- Numbers: every number in the post reproduced exactly. National counts (1,132 of 3,214; +40 on 3,207; 129 in, 89 out), all 15 Septembers bars and the ranking, all six-band endpoints and section numbers (374, 11.64%; 983, 30.58%; 60.27%, 60.98%, 30.37%), state net gains (MI 20/0, MN 10/0, OK 10 in 1 out, TN 9/0; next IA 7), every state-gap count stated (Sep 2026 14, Jun 2026 18, Aug 2021 18, pre-2020 max 4 both directions, ahead peak 28 in Mar 2021, 2025 trailing 0 to 3), Michigan Sep 2026 -4.96% vs +0.03%, gap -4.99, largest (next AZ -4.70).
- DATASETS.md difference: "CES vs QCEW 0.07 to 0.21 in each year 2015 to 2024" did not reproduce (monthly means 0.071 to 0.368; 2021 is highest). Fixed Nov 3 to monthly range 0.07 to 0.37 and pooled 0.16. Not in the post.
- Wording flags: (1) Katrina bullet says the parishes have no Sep 2025 data; they lack Sep 2005, so no 20-year change; (2) subtitle "up 40 from a year earlier": raw counts differ by 41, 40 is the matched universe; (3) "polar opposite signals" overstates (jobs flat, not rising), and LAUS is a model and QCEW a census; (4) the refinery paragraph implies a cause, hedged with "may", and sits against the bullet "This post does not say what caused the change"; (5) chart title fits June 2026 (18), September is 14.
- Could not check: whether BLS model changes play a part in 2026; which side of the gap is wrong; the interactive map.


- 2026-11-03: Wording fixes from the fourth tie-out applied (Katrina bullet now says September 2005 is missing; subtitle says net increase of 40 among counties with data in both years; state-gap chart title now cites June 2026 at 18). No numbers changed.

- 2026-11-04: Michigan employed vs payroll chart (sep26-03) back in the post, retitled "Michigan's two measures of work split apart in 2026". Text now says -4.5% since January 2025 to match the chart (SA). Same values as the first tie-out of this chart (-4.5%, +0.2%).

## October 2026 data refresh (December 28, 2026)

`data/raw/la.data.64.County` recomputed with separate code that uses none of `src/lfd`:

- October 2026: 1,129 of 3,214 in Structural Loss (35.13%). Matches the map.
- September 2026 after revision: 1,130 of 3,214; September 2025 to September 2026 on 3,207 counties: 133 in, 95 out, net 38. Matches the map.
- July and August 2026: 1,279 and 1,189, unchanged since the November pull.
- October 2025: 78 municipios only, so no national year-earlier comparison for October 2026.
