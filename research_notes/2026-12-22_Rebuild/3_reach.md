# Reach: why Reels stop near 1.5K, and what gets past it

2026-12-22. Public web pages plus our own logged numbers in `reports/`. No paid tools, no sign-ins, no live API pull.

## Short answer

- **1.5K is most likely the normal result for a very small account, not a penalty.** Instagram says it shows each eligible Reel to a small audience, then widens only for the ones that do best. Other datasets put typical Reels from tiny accounts in the same range (section 2).
- **Our Reels are failing the next step on seconds watched, then on sends.** In our logs, no Reel with under 13 seconds of average watch ever passed 2,300 plays (0 of 38). Of the Reels with 16 seconds or more and a skip rate under 30%, 11 of 15 did. Every December Reel is under 13 seconds.
- **Shares do not open the first door.** Turkey was at 5,405 plays with 12 shares. Singles' Day had 3.7 shares per 100 plays and stopped at 1,449. Shares separate a 5K Reel from a 50K one.
- No source proves the cause. This is the best fit to first-party statements and our data.

## How sources are ranked

| Tier | Meaning |
|---|---|
| **A** | Meta first-party: Instagram, Meta or Mosseri pages, filings, developer docs |
| **A2** | A Mosseri statement read through press or notes. I did not see the original |
| **B** | Large-sample study. All are observational, and most come from companies that sell tools |
| **C** | Opinion, small sample, or a figure I could not trace |
| **Own** | Our logs: 82 posted Reels, Oct 26 to Dec 22 |

"Old" marks anything from before 2026.

## 1. How Reels are ranked now

**What Instagram says**

| Statement | Tier, date |
|---|---|
| Each eligible Reel goes to a small audience, follower or not. The best performers go to a wider group, and so on. [Link](https://creators.instagram.com/recommendations-and-originality) | A, Apr 30 2024, old |
| Repeated in 2025: non-followers see it in a small group first, then larger ones. [Link](https://creators.instagram.com/blog/helping-creators-of-all-sizes-break-through) | A, Feb 26 2025, old |
| Still described that way: small creators' posts are shown to some non-followers to gauge response. [Link](https://www.socialmediatoday.com/news/instagram-chief-shares-algorithm-insights-and-posting-tips/831326/) | A2, Sep 24 2026 |
| Top three signals: watch time, likes, sends. Sends matter slightly more for people who don't follow you. [Link](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/) | A2, Jan 22 2025, old |
| Both percent watched and number of seconds count. [Link](https://www.socialmediatoday.com/news/instagram-longer-video-watch-time-versus-completion-rate/740916/) | A2, Feb 25 2025, old |
| The Reels system card predicts: watching under 3 seconds, watching longer than 95% of viewers of same-length Reels, resharing, commenting, following, using the audio. No weights given. [Link](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/) | A, Nov 11 2025, old but the current card |
| Sends per reach is one of the most important numbers for a new creator. [Link](https://uppbeat.io/blog/creator-news/whats-working-on-instagram-right-now-carousels-and-sends-says-adam-mosseri) | A2, Nov 3 2026 |

The common claim that a send is worth 3 to 5 likes has no primary source. Treat it as folklore (C).

**What changed in the second half of 2026**

| Change | Tier, date | For us |
|---|---|---|
| Nearly 45% of recommended Reels are under one day old, up more than 11 points from Q2 | A, Q3 call, Oct 21. [Transcript](https://s21.q4cdn.com/399680738/files/content_files/META-Q3-2026-Earnings-Call-Transcript.pdf) | The first day matters more |
| Reels ranking now scores sequences of Reels instead of each one alone, with richer watch-time signals | A, same | Effect on small accounts unknown |
| Mosseri's four principles: originality, recency, breaking content (small creators), larger models | A2, Sep 9 to 24, link above | Explanation, not a new rule |
| "AI-generated profile" label for profiles featuring an AI-made person. Unlabeled ones lose reach | A, [Aug 31](https://creators.instagram.com/blog/ai-generated-profile-label/) | Not us: our cast is cartoon |
| Unlabeled realistic AI images, video or **realistic-sounding audio** can't be recommended. Cartoons are exempt. The label itself carries no penalty | A, [Dec 2](https://creators.instagram.com/blog/evolving-our-approach-to-labeling-ai-generated-content) | **Gray area: our voices are AI** |

Just before that window: originality rules were extended to photos and carousels on [Apr 30](https://creators.instagram.com/blog/rewarding-original-creators-on-instagram/) (A).

I found no confirmed ranking change in November or December. One tracker says the same ([Dec 2026](https://keywordseverywhere.com/news/instagram-algorithm-updates/), C).

## 2. The ceiling

### Our own numbers

Each Reel's highest logged count, 82 Reels:

| Final plays | Reels | What they share |
|---|---|---|
| Under 700 | 12 (one was under an hour old) | 8 of the 11 settled ones had a skip rate over 43.5% |
| 1,200 to 2,100 | 55 | Median 0.07 shares per 100 plays |
| 2,300 and up | 13 | 12 of 13 averaged 16+ seconds watched |

So "1.5K whatever the quality" is not quite right. Weak openings stop near 150 to 250. Decent ones reach about 1.5K. A few go on.

Among the 30 Reels with a skip rate under 30%:

| Average watch | Reels | Passed 2,300 | Median percent watched |
|---|---|---|---|
| Under 13 s | 9 | **0** | 67% |
| 13 to 16 s | 6 | 1 | 47% |
| 16 s and up | 15 | **11** | 53% |

**Cutting to 15 seconds raised percent watched and lowered seconds watched.** December's median is 11 seconds. Schrodinger held 19 seconds at only 47% watched.

Limits of this finding:
- I chose the 13 and 16 second lines after seeing the data.
- Many winners share a period (Oct 27 to 28), a look and trending source material. After Oct 29 only 4 of 7 Reels met both conditions and escaped.
- Seconds watched partly reflects a better idea, not length alone.

**Shares, before and after breaking out**

| Reel | Early reading | Highest logged |
|---|---|---|
| Schrodinger | 2,505 plays, 1.0 per 100 | 428,789, 4.8 per 100 |
| Halloween | 8,583, 4.5 | 78,493, 6.0 |
| Turkey | 5,405, 0.2 | 29,214, 1.1 |
| Steak Guy | 2,128, 0.7 | 8,104, 0.3 |
| Singles' Day | | 1,449, **3.7** |
| Nobody Answered | | 2,269, 2.9 |

All four Reels logged above 18K had at least 1.1 shares per 100 plays. High shares without a strong hold did not travel. The "about 3% of reach" line in `ops/make.md` is not supported as a gate: Turkey passed at about 1%, and Singles' Day failed at 3.7%. (Those are per play. We have not logged reach.) The final 601K, 124K, 72K and 46K counts come from `ops/make.md`; I found no matching share counts.

### Is 1.5K normal for our size?

| Dataset | Result | Tier |
|---|---|---|
| [viral.app](https://viral.app/blog/insights/short-form-video-trends), about 79,000 cross-posted pairs, Apr to Aug 2026 | Median Reel 1,702 views. Median account about 119 followers | B, accounts chosen by tracking customers |
| Metricool, 2026, accounts up to 2,000 followers | Mean 1,484 views | B, but read secondhand: the [public page](https://metricool.com/the-state-of-short-form-social-media/) omits the figure |
| [Virlo](https://virlo.ai/data/youtube-shorts-vs-tiktok), Oct to Nov 2026, under 1K | Median 2,206 | B, leans toward videos already doing well |
| [Reelyze](https://getreelyze.com/research/instagram-reel-view-benchmarks), Aug 2026, under 1K | Median 478 | C, 85 accounts |

Ours is 1,587. That is normal or better. Our skip rate of about 30% also looks good beside the 65.5% average for brands with 1K to 5K followers ([Socialinsider](https://socialinsider.io/blog/instagram-reels-statistics/), Dec 2026, B). Brand accounts are a weak comparison.

### Each suspect

| Suspect | Evidence for | Evidence against | Verdict |
|---|---|---|---|
| **Too few seconds watched** | Seconds count (A2). Our 0 of 38 against 11 of 15 | Large studies find length barely matters under 90 s. Our data is confounded | **Most likely, medium confidence** |
| **Low sends** | Named signal, stronger for non-followers (A2). All our 18K+ Reels had 1.1+ per 100 | Turkey and Steak Guy escaped first on few. Singles' Day stalled on many | **Real, but the second gate. Medium-high** |
| Dead followers | Follower count and engagement are listed as minor signals ([2023](https://about.instagram.com/blog/announcements/instagram-ranking-explained/), A, old) | Mosseri: inactive followers neither cut nor help reach ([Mar 2025](https://www.luanwise.co.uk/mosseri-ask-me-anything-instagram-updates-march2025), A2, old). Trials skip followers and stalled at the same level: median 1,475 against 1,646 for regular. All our hits came from this account | Unlikely |
| Posting through the API | No first-party statement clears third-party API posting by name | Mosseri: scheduling doesn't affect reach ([Oct 23 2026](https://www.zoomsphere.com/reach-myths), A2). Our 601K and 124K Reels went out through our own app | Very unlikely |
| No trending audio | Audio is one listed signal (A). Reusing audio is predicted | No system card lists a trending bonus except song popularity in Search ([review of the cards](https://aubrium.com/blog/trending-audio-myth), Oct 2026, C). I found no good study. Our hits had none | Unlikely as the cause. Size unknown |
| AI labels | Since Dec 2 our realistic voices might need one | The ceiling existed in October. Reels after Dec 2 still got about 1.6K. The label carries no penalty | Not the cause. A live risk |
| Originality or duplicates | Accounts that mostly repost lose recommendations (A). Our hits were remakes of trending ideas | We draw everything ourselves, and an account blocked from recommendations should not reach 29K | Unlikely. Account Status not checked |
| Posting volume | 15+ posts in the prior week: 0.96x views ([Virev](https://virev.ai/blog/instagram-algorithm), Oct to Dec 2026, 10.4M reels, B) | 10+ a week: about 24% more reach per post than 1 to 2 ([Buffer](https://buffer.com/resources/how-often-to-post-on-instagram/), Aug 2025, B, old). Our 13 hourly posts on Nov 6 had a median of 1,476 | Not the cause |

We are also not at two a day: 17 Reels went out from Dec 2 to Dec 22, about 0.8 a day.

## 3. Format and channel questions

**Trial Reels: neutral as a test, not a growth tool.**
- Followers don't see them. Instagram can share one automatically if its first 72 hours go well ([Dec 2024](https://creators.instagram.com/blog/instagram-trial-reels), A, old).
- Mosseri is reported saying they almost always reach fewer people ([Buffer](https://buffer.com/resources/instagram-trial-reels/), Nov 2026, A2, clip not linked).
- I found no evidence of harm to other posts. The "80% more reach" claim has no source I could find.
- Own: 7 of 52 trials passed 2,300, against 6 of 30 regular Reels. The biggest hit was a trial.

**Length: no magic number.**
- Buffer, 2.7M Reels, each account against itself: everything under 90 s is within about 3%; 90 to 179 s is +7%; 180 s and over is -49% ([Nov 2026](https://buffer.com/resources/instagram-reels-length/), B).
- Virev: 10 s to 3 min are within 4% of each other (B).
- Socialinsider: 45 to 60 s had the most views ([Dec 2026](https://www.socialinsider.io/blog/instagram-reels-length/), B). It compares across accounts and labels the figure both median and average.
- So length alone won't fix this. It only allows more seconds if the story earns them. Our 64 s goat was watched for 11.5 s.

**Carousels: not a fix for reach.** Summaries of 2026 data have Reels ahead on reach under about 50K followers, while carousels earn more saves (B, read secondhand). We have no carousel data.

**Collab posts: the best outside lever, with a caveat.** For creators with 1K to 10K followers, collab Reels got a median 1.89x the views of their own other Reels ([Virev](https://virev.ai/blog/instagram-collab-posts), 138,773 creators, Nov 2026, B). Creators choose which posts become collabs, and we are below the studied size. The API takes up to 3 collaborators ([docs](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media), A). Trials can't have them.

**TikTok and Shorts: extra chances, not Instagram help.**
- I found no evidence that cross-posting lifts or hurts the Instagram copy. Visible watermarks do hurt it (A).
- The Reel beat the TikTok in 57% of pairs, so TikTok won about 43% (viral.app, B).

**Fresh account: not better on the evidence.**
- Mosseri advised keeping the account unless the pivot is extreme ([May 2025](https://www.socialmediatoday.com/news/instagram-advice-switching-content-approach-impacts/748315/), A2, old).
- He also says brand-new accounts can break out (Nov 2026, A2). That shows follower count isn't needed, not that ours is hurting.
- I found no controlled comparison. Unknown.

## 4. What drives sends

**There is no public dataset of what gets sent by DM on Instagram, by topic or format.** Lists of "what gets shared" are opinion (C). Meta says only that people reshare Reels over 4.5 billion times a day across Instagram and Facebook (A, Feb 2025, old).

Closest real evidence, none of it about Reels:

| Finding | Source |
|---|---|
| Sharing with one person, people focus on the receiver and pick what is useful to them. Sharing with many, they protect their image | [Barasch and Berger](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/05/Barasch-Berger-2014,-JMR_1.pdf), 2014, six studies, old |
| Content that feels relevant to me or to people I know gets shared more. Prompting that thought raised actual sharing | [Cosme et al.](https://dare.uva.nl/id/0f38eaa2-2a9f-44c9-8acb-80555eb459f1), Feb 2025, 2,559 people, news items, old |
| High-arousal emotion (awe, amusement, anger, anxiety) spreads more than low | [Berger and Milkman](https://journals.sagepub.com/doi/abs/10.1509/jmr.10.0353), 2012, NYT articles, old |

**Own data**
- High: Nov 1 pharmacy hero 8.6 per 100, Halloween 6.0, Curious George 5.7, Schrodinger 4.8, Singles' Day 3.7, Nobody Answered 2.9. Each shows a situation the viewer can pin on a specific friend or group that week.
- Low: December's 16 settled Reels got 13 shares on about 23,000 plays. Nearly all are facts that correct a belief, with a "send this to" line. The line alone doesn't create a send.
- Turkey is also a fact, but it settles an argument the family is about to have.

My reading (opinion): people send "this is you" or "this is us this week", not "did you know".

## 5. Changes, ranked

"Escape" means 2,300+ plays at 72 hours. The all-time rate is 13 of 82. December's is 0 of 16.

| # | Change | Confidence | Evidence | How we test it |
|---|---|---|---|---|
| 1 | **Write for 16+ seconds of average watch**: about 25 to 40 s, with a second turn near the middle. Keep skip under 30%. Stop using percent watched as the main score | Medium | Seconds count (A2). Own: 0 of 38 against 11 of 15. Against: length is flat in big studies | 20 Reels, alternating 15 to 18 s and 28 to 38 s, same look and topic type. Keep if the long set gets 4+ escapes of 10 and the short set 0 or 1. If long Reels stay under 13 s watched, the writing failed, not the idea |
| 2 | **Pick ideas by who sends it to whom, about what, this week.** Prefer same-day remakes of a trending premise, redrawn by us. Drop stand-alone corrections | Medium-high | Sends (A2), sharing research, all our 18K+ Reels | 10 situation ideas against 10 fact ideas, in the same looks. Compare shares per reach. Target 1+ per 100 plays. Keep if the median is at least 3x |
| 3 | **Make it and post it the same day as the moment** | Medium | 45% of recommended Reels are under a day old (A). Own: stalled Reels had a median 99% of their plays by the next day's report | Log hours from trend or event to post. Compare escapes under 24 h with over 48 h, 10 each |
| 4 | **Log views, reach, shares, skip and watch seconds at 1, 3, 6, 24 and 72 h** from our own app. Judge at 24 h | High that it's needed. It adds no reach itself | All five are in Meta's [insights docs](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media/insights) (A). Our logs are once a day, with no reach | After 20 Reels, check whether 3 h watch seconds or 3 h shares better predicts an escape |
| 5 | **Check Account Status now, and decide on the AI label.** Our publisher doesn't send `is_ai_generated`, which the API has supported since June 22 | High on the risk, low on any gain | Dec 2 rule and its no-penalty statement (A). Whether a cartoon with an AI voice needs it is not addressed | Austin checks Account Status in the app. If he approves the label, compare the next 10 with the last 10. Expect no change |
| 6 | **One collab a week** with a small creator in the same humor | Medium | 1.89x median (B, not causal) | 6 collabs against the 6 solo Reels nearest in time. Keep at 1.5x median. Austin approves each partner and message |
| 7 | **Post clean, unwatermarked files to TikTok and Shorts** | Medium for extra chances, low for helping Instagram | TikTok won about 43% of pairs (B) | 20 Reels on all three. Keep any platform with an escape or a better median |
| 8 | **Keep this account, and settle API and audio with one control.** No follower purge or restart | High on keeping it. Low that the control finds anything | Our hits came from here. Scheduling doesn't hurt (A2) | 12 Reels alternating: 6 through the API, 6 posted by hand with in-app music under the voice. Act only on a 1.5x median gap. Meta's audio API needs Facebook Login ([Jun 2026](https://developers.facebook.com/documentation/instagram-platform/changelog/), A); our app uses Instagram Login |

Run 1 and 2 first, and not on the same Reels, or we won't know which one worked. With 10 per side only large differences will show.

## 6. Unknown

- Real signal weights, and the size of each test audience. Instagram publishes neither.
- Whether low watch seconds causes the stall or just marks weaker ideas. Change 1 tests this.
- How many of our 1.5K plays are followers. Meta's per-Reel docs list no follower split. The app's own insights may show it.
- Our Account Status.
- Whether an AI voice on a cartoon needs a label.
- Whether trending audio helps a small account.
- Whether a fresh account would do better.
- What gets sent by DM on Instagram, by topic.
