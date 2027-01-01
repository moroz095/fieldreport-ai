# FieldReport AI

Turn daily store visit messages into a plan vs. actual summary. Python 3.10+,
standard library only. Use as a command-line tool or import from a bot worker.
No chat credentials, polling, outbound messages or database required.

## Try it offline

    python fieldreport.py demo.json
    python fieldreport.py demo.json --json
    python -m unittest -v

The synthetic example reports 19 visits against a target of 30 (63.3%).
One repeated event is ignored, one forecast needs review and one rep is missing.
Offline mode only accepts a whole message like "Визиты: 9" or "Visits=9".

## Free-text extraction

Set OPENAI_API_KEY in the process environment using a secret manager.
Optionally set OPENAI_MODEL (default gpt-4o-mini). Run:

    python fieldreport.py natural.json --ai --json

Expected counts for the synthetic example are 9, 0 and unknown.
AI mode makes a potentially billable Responses API request per eligible message.
Only message text is included as input. Remove identifiers and confidential details
before use. The request sets store=false. See the [API data guide](https://developers.openai.com/api/docs/guides/your-data/).
Tests mock HTTP and do not measure extraction accuracy. A model can select the
wrong number even when it appears in the source. Review results before decisions.

## Integration

Prepare one JSON object per team and local calendar day. Supply plans keyed by
pseudonymous rep ID (1–32 ASCII letters, digits, underscores or hyphens), and a
reports array of {id, rep, text}. Use a globally unique string per message.
Each rep should send one cumulative total. Plans are integers 1–999.
Pipe JSON to standard input with a dash in place of the filename.

    from fieldreport import summarize, extract, render
    result = summarize(batch, parser=extract)
    draft = render(result)

The caller handles authentication, day boundaries, scheduling and delivery.
Deduplication is scoped to the batch. Reused IDs with changed data or unknown reps
reject the batch. Multiple distinct reports from one rep, ambiguous text, counts
outside 0–999 and messages over 1500 characters require review. Missing counts remain
null. Reported percentage uses the full team plan, including missing reps.
Exit codes are 0 for processed batches and 2 for input or API errors.
For API errors inspect the partial JSON and retry failed rows before delivery.

## Contributing

Run the offline tests before submitting a patch. Include a synthetic regression
case for parser changes. Never submit real reports or credentials.
Licensed under Apache-2.0.
