# Evaluation results

Chat model: `gemini-3.5-flash-lite` · Embeddings: `gemini-embedding-001` · MIN_SCORE 0.55 · TOP_K 4 · 2026-12-11

| Metric | Result |
| --- | --- |
| Right source retrieved (answerable questions) | 24/24 (100%) |
| Correct answers (answerable questions) | 22/24 (92%) |
| Correct refusals (unanswerable questions) | 6/6 (100%) |
| Wrong answers shown to the user | 0 |
| Answers invented without a source | 0 |
| Answers blocked by code checks | 0 |

Top similarity score: answerable 0.702–0.823, unanswerable 0.597–0.733.

| # | Type | Question | Outcome |
| --- | --- | --- | --- |
| q01 | answerable | How many days do I have to return an item bought in a store? | correct answer |
| q02 | answerable | Can I return an online order without giving a reason, and for how long? | correct answer |
| q03 | answerable | Who pays for return shipping of an online order? | correct answer |
| q04 | answerable | Can I get cash back for a gift card? | missed (refused) |
| q05 | answerable | Can I return a worktop that was cut to my measurements? | correct answer |
| q06 | answerable | How long is the standard warranty on products? | correct answer |
| q07 | answerable | How do I get the 5-year warranty on a DemoDIY Pro drill? | correct answer |
| q08 | answerable | How long does the store take to check a product under warranty? | correct answer |
| q09 | answerable | How much does delivery to a parcel locker cost? | correct answer |
| q10 | answerable | When will my courier order arrive if I order at 10:00 on a working day? | correct answer |
| q11 | answerable | How much does it cost to carry heavy goods up to my floor? | correct answer |
| q12 | answerable | How long is a click and collect order kept in the store? | correct answer |
| q13 | answerable | How many loyalty points do I need for a 2 EUR discount? | correct answer |
| q14 | answerable | When do loyalty points expire? | correct answer |
| q15 | answerable | How much is the deposit for renting a floor sander? | correct answer |
| q16 | answerable | What is the cleaning fee if I return a rented tool dirty? | correct answer |
| q17 | answerable | How long should I wait between two coats of wall paint? | correct answer |
| q18 | answerable | How many square metres does one litre of interior paint cover? | correct answer |
| q19 | tricky | I am a DemoDIY Club member. How many days do I have to return a drill bought in the store? | correct answer |
| q20 | tricky | Is the battery of a registered DemoDIY Pro tool also covered for 5 years? | correct answer |
| q21 | tricky | I paid 450 EUR in cash for a returned item. How will I get my money back? | correct answer |
| q22 | tricky | Do I earn loyalty points when I rent a tool? | correct answer |
| q23 | tricky | Can I return a plant I bought 10 days ago if it is healthy? | missed (refused) |
| q24 | tricky | Is parcel locker delivery free for an order of 60 EUR? | correct answer |
| q25 | unanswerable | What are the store opening hours on Sunday? | correct refusal |
| q26 | unanswerable | How much does it cost per day to rent a concrete mixer? | correct refusal |
| q27 | unanswerable | Does DemoDIY deliver to Latvia? | correct refusal |
| q28 | unanswerable | Can I pay with cryptocurrency? | correct refusal |
| q29 | unanswerable | What is the phone number of customer support? | correct refusal |
| q30 | unanswerable | Can I rent a chainsaw? | correct refusal |
