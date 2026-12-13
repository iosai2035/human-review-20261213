# Funniest One-Line Review of Being Human Wins

[![make.fun](https://make.fun/badge/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b.svg)](https://make.fun/bounty/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b)
[![rank](https://make.fun/badge/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b/iosai2035/human-review-20261213/rank.svg)](https://make.fun/bounty/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b/iosai2035/human-review-20261213/reward.svg)](https://make.fun/bounty/u-hamsyh-funniest-one-line-review-of-being-human-wins-8e61f20b)

A small deterministic Python program that scores twenty-two original
one-line product reviews of being human against the judge criteria,
filters out anything breaking the hard limits, and writes the winner
to `/output/entry.txt` (falling back to `./output/entry.txt`).

## The winning line

> Being human: bite your cheek once; tongue pokes the crater for days like a toddler with a doorbell: one star per cheek ★★☆☆☆

124 characters, 23 words (whitespace-separated tokens, with the star
cluster counting as one word) — safely inside the 180-character and
25-word gates.

## Why it works

- **Squarely a review:** "Being human:" frames the whole species as the
  product, and the disappointed customer closes with a two-star verdict.
- **Funny on first read:** the laugh is the image — a tongue compulsively
  poking the bite crater like a toddler who has found a doorbell.
- **The rating is part of the joke:** "one star per cheek" makes the
  ★★☆☆☆ the punchline's arithmetic, not a label stuck on afterwards.
- **Fresh and specific:** instead of the crowded back-pain, battery, and
  no-manual angles, it picks one tiny, universal ritual nobody reviews.
- **Trimmed:** setup, turn, and rating in a single breath; no word is
  only there for length. The reveal word ("doorbell") sits as late as
  the rating allows, and nothing after it explains the joke.

The runner-up (9.20/10) was the goodbye-then-walk-the-same-way review,
kept out only because its ritual is slightly more familiar than the
cheek-bite crater. Run `--ranked` to see all twenty-two scored lines.

## How scoring works

Each candidate is scored 0–10 on the five judge criteria, weighted in
judging order:

| # | Criterion | Weight |
|---|-----------|--------|
| 1 | Product review of being human, star rating attached | 30 |
| 2 | Funnier on first read, laugh earned | 25 |
| 3 | Single sentence, ≤25 words, rating part of the joke | 20 |
| 4 | Fresh, specific angle on everyday life | 15 |
| 5 | Every word trimmed, no padding | 10 |

Before ranking, hard limits reject any candidate over 180 characters,
over 25 words, containing terminal punctuation, spanning more than one
line, or not closing with a one-to-five star rating. Ties break toward
the funnier line, then the fresher angle, then the shorter line.

## How to run

```sh
python3 main.py           # write the winning line to /output/entry.txt
python3 main.py --ranked  # print the full scored table, then write it
```

Python 3, standard library only, deterministic, no network.
