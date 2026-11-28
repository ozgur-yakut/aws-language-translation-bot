
# Test Cases – AWS Language Translation Bot

## Overview

This document describes the manual functional and integration tests performed on the AWS Language Translation Bot.

The application uses Amazon Lex V2, AWS Lambda, and Amazon Translate. Testing was performed using the AWS Lambda console, the Amazon Lex V2 test interface, and Amazon CloudWatch Logs.

## Test Environment

| Component | Configuration |
|---|---|
| AWS Region | eu-central-1 (Frankfurt) |
| Backend | AWS Lambda (Python) |
| Conversational Interface | Amazon Lex V2 |
| Translation Service | Amazon Translate |
| Monitoring | Amazon CloudWatch |
| Testing Method | Manual functional and integration testing |

## Test Results

### TC-01: Direct Lambda Invocation – German to English

**Objective:** Verify that the Lambda function can translate text directly without Amazon Lex.

**Test input:**

```json
{
  "text": "Guten Morgen, wie geht es dir?",
  "source_language": "de",
  "target_language": "en"
}
```

**Expected result:** The Lambda function successfully returns an English translation with status code `200`.

**Observed result:**

```json
{
  "statusCode": 200,
  "translated_text": "Good morning, how are you?"
}
```

**Status:** Passed

### TC-02: Direct Lambda Invocation – Missing Text

**Objective:** Verify that the Lambda function handles missing translation input without an unhandled exception.

**Test input:**

The existing `TestHelloLambda` event, which did not provide a translation text.

**Expected result:** A controlled validation error with status code `400`.

**Observed result:**

```json
{
  "statusCode": 400,
  "error": "Please provide valid translation information."
}
```

CloudWatch also recorded:

```text
WARNING Invalid or missing translation input
```

**Status:** Passed

### TC-03: Amazon Lex V2 – German to Turkish

**Objective:** Verify the complete chatbot translation workflow.

**Test input:**

- Intent: `TranslateText`
- Text: `Guten Morgen`
- Source language: `German`
- Target language: `Turkish`

**Expected result:** Amazon Lex collects the required slot values, invokes Lambda, and displays the Turkish translation.

**Observed result:** The chatbot successfully returned `Günaydın`.

**Status:** Passed

### TC-04: Amazon Lex V2 – English to French

**Objective:** Verify translation using another supported language combination.

**Test input:**

- Intent: `TranslateText`
- Text: `Good morning, how are you?`
- Source language: `English`
- Target language: `French`

**Expected result:** The chatbot returns a French translation.

**Observed result:** The translation was completed successfully through Amazon Lex V2.

**Status:** Passed

### TC-05: CloudWatch Logging

**Objective:** Verify that application log messages are recorded during a successful Lex-triggered translation.

**Test input:** A German-to-Turkish translation request through Amazon Lex V2.

**Expected result:** CloudWatch displays execution details and application INFO log messages without logging the user's original translation text.

**Observed result:**

```text
INFO Translation started: de -> tr
INFO Translation completed successfully
```

The Lambda invocation completed successfully, and its execution metrics were available in CloudWatch Logs.

**Status:** Passed

## Test Summary

| Test ID | Test Case | Status |
|---|---|---|
| TC-01 | Direct Lambda invocation – German to English | Passed |
| TC-02 | Missing translation input | Passed |
| TC-03 | Lex V2 – German to Turkish | Passed |
| TC-04 | Lex V2 – English to French | Passed |
| TC-05 | CloudWatch logging | Passed |

**Total: 5 passed, 0 failed among the documented tests.**

## Additional Tests Planned

The following scenarios have not yet been fully verified against the improved implementation:

- Unsupported language codes in a direct Lambda invocation
- Missing or invalid Lex slot values
- AWS API access-denied errors
- Temporary Amazon Translate service failures
- Automated unit tests using `pytest`

## Notes

These results document manual checks of a functional prototype. They do not represent exhaustive automated testing or production readiness.

The test documentation intentionally excludes AWS account identifiers, credentials, and private user information.
