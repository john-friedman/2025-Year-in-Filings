# 2025 Year in Filings

Inspired by Michelle Leder's [LinkedIn Post](https://www.linkedin.com/pulse/2025-year-filings-michelle-leder-qc5xc/). I was curious what the results would look like using [datamule](https://github.com/john-friedman/datamule-python).

## Replication
Needs an api key from [datamule's dashboard](https://datamule.xyz/).


## Number of filings over time

![Number of Filings over time](filings_per_year.png)

## Most common filings over time

![stacked](filings_by_type_stacked_top10.png)

> In 2025, there were just over 850,000 filings made to the SEC, which is essentially flat when compared to 2024, according to my friends at Kscope.io which pulled the data for me this year.

My numbers are different. Likely a definitions disagreement. I'm counting as a filing anything released in the EDGAR master index.

## Friday Night Dump (8-K)

> 8Ks remain one of the most popular filings and there were 67,563 of those filed last year. Of that, roughly 11% were filed after markets closed at 4 pm on Friday afternoon, what I call the Friday Night Dump. That’s a slight decrease from 2024, when 12% of all 8Ks filed were done late on a Friday afternoon, but still shows that companies tend to wait until late on a Friday to disclose. 

![fridaydump](friday_8k_filings_by_market_timing.png)

```
Percent of total 8-Ks filed after market close on Friday: 12.00%
```

11% and 12% are very close. Possible I made a mistake in my code (vibe coding) or definitional difference (I used 8-K and 8-K/A).

>While I don’t have stats on this, the number of filings that announce an executive or director departure seem to peak on a Friday afternoon, based on my own review of filings.

Here is `Item 5.02, Departure of Directors or Principal Officers; Election of Directors; Appointment of Principal Officers;` over time. I did a naive estimation for if the text includes 'departure' twice (first departure is title, second would be actual departure). Looks correct!

![departures](departure_filings_timing_analysis.png)




## Biggest Filing by bytes
| accessionNumber | submissionType | filingDate | size (sec reported) | size (actual) |
|-----------------|----------------|------------|------|-------------------|
| 114554925049987 | NPORT-P | 2025-07-30 | 494560403 | 494560575 |
| 114554925015740 | NPORT-P | 2025-03-03 | 476501114 | 476501452 |
| 114554925003521 | NPORT-P | 2025-01-27 | 468246436 | 468246441 |
| 162828025020673 | DEF 14A | 2025-04-29 | 425734637 | 309800464 |
| 114554925003434 | NPORT-P | 2025-01-27 | 420757111 | 420757199 |
| 114554925003489 | NPORT-P | 2025-01-27 | 416216443 | 416216531 |
| 114554925057630 | NPORT-P | 2025-08-29 | 409877701 | 409878036 |
| 114554925003392 | NPORT-P | 2025-01-27 | 405817564 | 405817652 |
| 114554925015724 | NPORT-P | 2025-03-03 | 404856347 | 404856600 |
| 162828025017760 | 20-F | 2025-04-15 | 393696977 | 366259165 |

### Biggest 10-K (words, characters)

Words calculated via `len(tenk.text.split())` and characters from `len(tenk.text)` using datamule's built in [text function](https://john-friedman.github.io/datamule-python/datamule-python/portfolio/document/#documenttext).

| accession         | words  | chars   | url |
|-------------------|--------|---------|-----|
| 180349825000021   | 323664 | 5405086 | [Link](https://www.sec.gov/Archives/edgar/data/1803498/000180349825000021/0001803498-25-000021-index.html) |
| 6598425000012     | 308906 | 2918473 | [Link](https://www.sec.gov/Archives/edgar/data/65984/000006598425000012/0000065984-25-000012-index.html) |
| 108131625000004   | 284099 | 2316471 | [Link](https://www.sec.gov/Archives/edgar/data/1081316/000108131625000004/0001081316-25-000004-index.html) |
| 181255425000009   | 247754 | 2170801 | [Link](https://www.sec.gov/Archives/edgar/data/1812554/000181255425000009/0001812554-25-000009-index.html) |
| 147676525000096   | 242846 | 2494476 | [Link](https://www.sec.gov/Archives/edgar/data/1476765/000147676525000096/0001476765-25-000096-index.html) |
| 165588825000007   | 237080 | 2093211 | [Link](https://www.sec.gov/Archives/edgar/data/1655888/000165588825000007/0001655888-25-000007-index.html) |
| 177573425000022   | 236273 | 1740782 | [Link](https://www.sec.gov/Archives/edgar/data/1775734/000177573425000022/0001775734-25-000022-index.html) |
| 128703225000232   | 210176 | 1934785 | [Link](https://www.sec.gov/Archives/edgar/data/1287032/000128703225000232/0001287032-25-000232-index.html) |
| 152746925000016   | 199922 | 2971206 | [Link](https://www.sec.gov/Archives/edgar/data/1527469/000152746925000016/0001527469-25-000016-index.html) |
| 490425000027      | 197429 | 2223006 | [Link](https://www.sec.gov/Archives/edgar/data/4904/000000490425000027/0000004904-25-000027-index.html) |

Took ~60s to download. ~1 hour to process.

>  According to Fintool, the largest 10-K made by a large company was this one by [Citigroup](https://www.sec.gov/Archives/edgar/data/831001/000083100125000067/0000831001-25-000067-index.htm), which clocked in at 195,000 words.

Fintool is wrong. That 10-K root form doesn't crack the the top ten. Blackstone Private Credit Fund is almost twice as long. Word counts can be misleading, so here is page count (377 vs 577) from chrome pdf viewer.

## Notes

If you look at the code, it's spaghetti. This is because I had Claude right it, then gave it a quick look over for correctness. Some parts took more attention than others.

Sort of neat to be in the end of software as a bottleneck. Systems architecture still is.