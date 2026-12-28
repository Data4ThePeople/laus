---
title: "September 2026 update: 35% of counties in structural labor force loss"
subtitle: 1,132 U.S. counties were in structural loss in September, a net increase of 40 among counties with data in both years. Half the increase is in Michigan, and we are checking those numbers.
slug: labor-force-september-2026
date: 2026-11-04
time: 06:30:00-05:00
updated: 2026-12-28
updated_time: 18:52:00-05:00
section: Data 4 Thought
hero: images/v2/labor-force-september-2026-hero-1680x1080.png
hero_alt: Labor force loss across U.S. counties. Share in structural loss, each September. Bar chart of the share of U.S. counties and Puerto Rico municipios in structural labor force loss each September from 2012 to 2026. The bars rise from 12.3% in 2012 to a high of 36.2% in 2022, dip to 31.6% in 2024, then rise to 35.2% in 2026, which is blue. Earlier years are gray.
meta_title: Labor Force Decline by County: September 2026 Update
description: In September 2026, 35% of U.S. counties had a labor force more than 10% below 20 years earlier. But two BLS measures of work now disagree in some states.
keywords: labor force by county, structural labor force decline, counties losing workers, county labor force data, labor force September 2026, household survey vs payroll jobs, CPS response rates, Michigan labor force
schema_type: article
drop_cap: true
heading_spacer: 20px
caption_spacer: 20px
dividers: false
---

# September 2026 update: 35% of counties in structural labor force loss

## The national picture

::: spacer 5px

The Bureau of Labor Statistics (BLS) posted county labor force data through September 2026 on October 28, 2026. In September, 1,132 of 3,214 U.S. counties and Puerto Rico municipios were in structural labor force loss. That means their labor force was more than 10% below the same month 20 years earlier. It works out to 35.2% of all counties. The map below, from our free [interactive labor force map](https://www.data4thepeople.com/p/labor-force-history-viz), shows every county's 20-year change, month by month, through September 2026.

<iframe src="https://data4thepeople.github.io/laus/#month=2026-09" width="100%" height="780" style="border:0" title="Twenty-year change in labor force by county"></iframe>
::: spacer 5px

Looking at the 3,207 counties with data in both years, the number of counties in structural loss rose by 40 from September 2025. In all, 129 counties entered the structural loss group while 89 left it. These are the figures BLS first published. BLS has since revised September to 1,130 counties, up 38 from a year earlier.

The chart below shows the share of counties in structural loss for every September since 2012. September 2026 is the third highest, behind two post-COVID years: 2022 (36.2%) and 2021 (35.5%).

#### Structural labor force loss, every September since 2012

![Bar chart of the share of U.S. counties and Puerto Rico municipios in structural labor force loss each September from 2012 to 2026. The share rises from 12.3% in 2012 to 26.6% in 2019, jumps to 33.8% in 2020, peaks at 36.2% in 2022, falls to 31.6% in 2024, then rises to 34.0% in 2025 and 35.2% in 2026. The 2026 bar is blue and the earlier years are gray.](images/v2/sep26-01-septembers.png)
*Percent of U.S. counties and Puerto Rico municipios whose labor force is more than 10% below the same month 20 years earlier. September 2026: 1,132 of 3,214. Source: BLS LAUS.*

## The other five bands

::: spacer 5px

In September 2026, 374 counties (11.6%) had a labor force at least 20% larger than 20 years earlier, the Superstars and Hyper-Growth bands together. That is the lowest share of any September since 2012, when it was 983 counties (30.6%).

At the other end, 60.3% of counties had a smaller labor force than 20 years earlier, counting structural loss and at-risk contraction together. That is close to 2021 and 2022 (61.0% in both) and up from just 30.4% in 2012.

The chart below shows the share of counties in each band for every September since 2012.

#### Fewest fast-growing counties of any September since 2012

![Six small bar charts, one per band, showing the share of U.S. counties and Puerto Rico municipios in that band each September from 2012 to 2026, with 2026 in blue. Structural Loss rises from 12.3% to 35.2%. At-risk Contraction rises from 18.0% to 25.0%. Below-trend Growth falls from 22.9% to 18.2%. Keeping Pace falls from 16.1% to 9.9%. Superstars falls from 18.2% to 7.4%. Hyper-Growth falls from 12.4% to 4.3%.](images/v2/sep26-09-septembers-bands.png)
*Percent of U.S. counties and Puerto Rico municipios in each band, by change in labor force from the same month 20 years earlier. September of each year. Source: BLS LAUS.*

## But can we trust the latest data?

::: spacer 5px

One state accounts for half of the net increase of 40 counties. In Michigan, 20 counties entered structural loss in the past year and none left. The next largest net gains were in Minnesota (10), Oklahoma (9) and Tennessee (9).

Initially, the rest of this post was about Michigan and its rapid labor force decline in 2026. But as we worked through our validation steps of the data, something concerning arose. Michigan's labor data in this BLS database disagrees with Michigan's data in another BLS labor database. Now, the two databases are different. They are based on surveys of different people. The data in our labor force visualization comes mainly from a survey of American households. The other data comes from a survey of businesses. If we asked the first group of Michiganders, "how many of you are employed," and the second group, "how many employed people do you have," the answers should be at least similar, right? They are not. The employer data says jobs are flat in Michigan. The population data says that employed residents are down an astounding 4.5% since January 2025. The chart below shows both Michigan measures since January 2024.

#### Michigan’s two measures of work split apart in 2026

![Line chart from January 2024 to September 2026 showing the change since January 2025 in two Michigan series, seasonally adjusted. Payroll jobs, in orange, stay within a fraction of a percent of zero and end at plus 0.2%. Employed residents, in blue, decline slowly through 2025, then fall faster in 2026 and end at minus 4.5%. The employed residents line has a gap at October 2025, when no estimate was published.](images/v2/sep26-03-mi-labor-force-jobs.png)
*Percent change since January 2025, seasonally adjusted. Employed residents counts people living in Michigan who have a job. Payroll jobs counts nonfarm jobs at Michigan employers. Source: BLS LAUS and CES.*

So, we went looking through other states' data. The chart below shows the problem. It takes a minute to sink in, but it's worth the effort. For each state, we compare two numbers: how much the count of employed residents (based on the household survey) changed from a year earlier, and how much the count of jobs (as reported by employers) changed. If those two numbers are within 2 percentage points of each other, the state is not counted.

Each pair of bars is one month. A bar below the line counts the states where employed residents trailed jobs by 2 points or more, like Michigan. A bar above the line counts the states where employed residents ran ahead of jobs by 2 points or more. When the two measures roughly agree, as they did in most months from 2015 to 2019, the bars stay short. A tall bar means many states got very different answers from the two measures in the same month.

#### States where residents’ jobs and employers’ jobs disagree

![Monthly bar chart, January 2015 to September 2026: the number of states, of 50 plus DC, where the one-year change in employed residents differs from jobs by 2 points or more. Blue bars above the line: residents ran ahead. Orange bars below: they trailed. A dashed line marks March 2020. Before it, counts stay under 5. Up to 28 states ran ahead in 2020 and early 2021. Trailing counts reach 18 in August 2021, are 0 to 3 in 2025, then 18 in June 2026 and 14 in September.](images/v2/sep26-11-state-gaps.png)
*Number of states, of 50 plus DC, where the one-year change in employed residents differs from the one-year change in jobs by 2 points or more. Not seasonally adjusted. Jobs from tax records through March 2026, then the payroll survey. No estimate for October 2025. Source: BLS LAUS, QCEW and CES.*

Clearly, in 2020, COVID was a shock to our labor force and to the surveys that measure it. Models that hadn't really been stressed in the past were stressed, and BLS tried to make changes in real time. It reminds me of a shock to a refinery and the control room operator trying to monkey with the valves to get the system back to homeostasis. But if you move the valves too much, you risk making the problem worse. Something like that may be happening now. The result is that the two primary measures of our workforce are spitting out conflicting signals for some states. One says Michigan is losing employed residents at an alarming clip. The count of jobs says nothing is changing. Not knowing which one is correct may be even scarier than knowing.

We will be coming back to this wonky but immensely important topic in the coming weeks and months. Our goal here at Data 4 The People is to bring public data to you in a form that can bring insight, spur discussion, and lead to positive change. But we have to go into working with public data with a skeptical eye, especially as government agencies rely on models stretched thin to gross up surveys with [worsening response rates](https://www.bls.gov/cps/methods/response_rates.htm). We'll do our best to uncover discrepancies between datasets to help you understand what to trust, and what to hold lightly.

::: divider

## What this does not tell you

::: spacer 5px

- County labor force figures are model estimates, not direct counts. BLS controls them to a state or area total, so a small county's number is partly a share of a larger estimate.
- The 2026 figures are preliminary and are expected to change in the early-2027 revision.
- Employed residents and job counts measure different things: people where they live versus jobs where they are. They are not expected to match exactly. Job counts from employer tax records (QCEW) are about six months behind, so April to September 2026 uses the payroll survey, which is itself a sample survey and will be checked against QCEW when those counts come out.
- Seven New Orleans-area parishes have no 20-year comparison for September 2025 because their September 2005 data are missing after Hurricane Katrina. That is why the year-over-year comparison uses 3,207 counties.
- We do not yet know what is causing the gap between the surveys and the job counts. The refinery comparison is a possibility, not a finding.

## How we built this

::: spacer 5px

Each county is compared with its own labor force in the same month 20 years earlier, using BLS Local Area Unemployment Statistics (not seasonally adjusted). A county is in structural loss when that change is below -10.0%. Comparisons over time always use the same month. For the survey check, we compare each state's one-year change in employed residents (Local Area Unemployment Statistics) with its one-year change in jobs, month by month, not seasonally adjusted: jobs from the BLS Quarterly Census of Employment and Wages through March 2026, and from the BLS Current Employment Statistics payroll survey after that. Code and method notes are in our [GitHub repository](https://github.com/Data4ThePeople/laus). For a guide to reading the map, see [Five takeaways from our new labor force map](https://www.data4thepeople.com/p/five-takeaways-labor-force-decline).
