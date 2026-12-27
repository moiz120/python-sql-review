# Wirefinch | Can you trust the booking report?

A Python and SQLite work sample for reviewing generated answers. The three examples use fictional records and deliberately flawed candidate answers. All calculations run locally. No external service, account, API key or installed package is required beyond Python with SQLite.

## Run the review

Extract the ZIP. In VS Code, open the extracted folder and run these commands in the terminal with Python 3.12 or later. On macOS or Linux, replace `python` with `python3` if needed.

```sh
python review.py
python -m unittest -v
```

The first command prints the three results below. The second runs 12 checks. Read the candidate and reference SQL side by side in `review.py`. The database lives in memory for a single run.

## 1. What share of leads currently have a booking?

**Candidate answer** — Four booking events for five leads gives 80%.

**Verdict** — Incorrect. The query runs, but one lead can produce several events. We want each lead's latest status. Business revision takes priority over arrival order. If revisions tie, the larger event ID wins in this example.

| Lead | Event history in arrival order | Current status | Count as booked? |
|---|---|---|---|
| 1 | Booked v1, booked v2 | Booked | Yes |
| 2 | Cancelled v2, booked v1 | Cancelled | No |
| 3 | Pending v1 | Pending | No |
| 4 | No events | Unknown | No |
| 5 | Booked v1 | Booked | Yes |

**Reference answer** — Two of five leads have a current booking, or **40%**. Rank events per lead, then left join the latest event to the full lead list. Counting distinct leads with any booking would still give 60% because it includes the cancellation. For an empty lead list, report no rate.

**اردو** — پانچ میں سے صرف دو افراد کی بکنگ برقرار ہے، اس لیے درست شرح ۴۰ فیصد ہے۔ پہلے شخص کی بکنگ دو بار درج ہوئی اور دوسرے کی بکنگ منسوخ ہو چکی ہے۔ جس شخص کی کوئی بکنگ درج نہیں، اسے بھی کل تعداد میں شامل رکھیں۔

## 2. Does the evaluation measure performance on new leads?

**Candidate answer** — The training and test rows are different, so the evaluation is valid.

**Verdict** — Insufficient. Training IDs are 1, 2, 3 and test IDs are 1, 4, 5. Different rows can describe the same lead. The model could learn information specific to lead 1.

**Reference answer** — Assign every record for one lead to a single group before splitting. Move the test record for lead 1 into training, leaving leads 4 and 5 for testing. Check that the intersection is empty. This checks for shared IDs only. If predicting future cases, also check dates and whether features were actually available at prediction time.

**اردو** — پہلی درخواست کا کچھ ریکارڈ تربیت اور کچھ جانچ کے لیے استعمال ہوا ہے۔ اس لیے یہ نتیجہ نئی درخواستوں پر کارکردگی کا درست اندازہ نہیں دیتا۔ ایک ہی درخواست کا پورا ریکارڈ ایک ہی گروپ میں رکھیں۔

## 3. Is 90% accuracy enough to trust the urgent-enquiry filter?

**Candidate answer** — Yes. Nine out of ten classifications are correct.

**Verdict** — The arithmetic is correct. The recommendation is unsupported. Nine enquiries are routine and one is urgent. The classifier marked all ten as routine.

**Reference answer** — Accuracy is 9/10. Urgent recall is 0/1, or **0%**. Keep human review in place and evaluate more urgent examples before deciding whether to automate routing. If there are no urgent examples, recall is undefined. These ten examples are illustrative and cannot establish real-world performance.

**اردو** — دس میں سے نو معمول کی درخواستیں درست پہچانی گئیں، لیکن واحد فوری درخواست بھی معمول کی قرار دی گئی۔ اس لیے ۹۰ فیصد درستگی کے باوجود نظام فوری درخواست شناخت کرنے میں ناکام رہا۔

## Reproduce a change

In a copy of `review.py`, change the status of event 103 from `cancelled` to `booked`. The current share should rise from 40% to 60%. The original fixture tests should now flag the change. Restore the original value before rerunning the suite.

For a local walkthrough, show the two SQL queries, inspect lead 2, run the program, and explain the difference between counting events and counting people. Use only the synthetic records included here.

