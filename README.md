# AWS Language Translation Bot

A serverless, conversational language translation chatbot built with **Amazon Lex V2, AWS Lambda, Amazon Translate, and Python**.

This project was developed as a hands-on exercise to explore AWS cloud services, serverless application development, API integration, IAM permissions, and application monitoring.

## Project Overview

The chatbot allows users to translate text between supported languages through a conversational interface.

Amazon Lex V2 collects the user's text, source language, and target language. An AWS Lambda function written in Python processes the request and calls Amazon Translate through the Boto3 SDK.

The translated text is then returned to the user through Amazon Lex.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend application logic |
| Amazon Lex V2 | Conversational interface and slot collection |
| AWS Lambda | Serverless backend execution |
| Amazon Translate | Machine translation service |
| Boto3 | AWS SDK for Python |
| AWS IAM | Permissions for accessing AWS services |
| Amazon CloudWatch | Logging and troubleshooting |
| GitHub | Source code version control and documentation |

## Architecture

The application follows a serverless architecture:

```text
User
  |
  v
Amazon Lex V2
  |
  | Collects user input
  v
AWS Lambda (Python)
  |
  | Calls the Translate API using Boto3
  v
Amazon Translate
  |
  | Returns translated text
  v
AWS Lambda
  |
  | Returns a Lex V2 response
  v
Amazon Lex V2
  |
  v
User receives translation
```

**Amazon CloudWatch** collects Lambda execution logs, while **AWS IAM** controls the Lambda function's access to Amazon Translate.

## Features

- Conversational text translation using Amazon Lex V2
- Support for English, German, Turkish, French, and Spanish
- Serverless backend implemented in Python
- Amazon Translate integration using Boto3
- Reusable translation function to reduce code duplication
- Input validation and exception handling
- Application logging using Python's logging module
- Error reporting without logging the user's translation text
- Support for both Lex V2 requests and direct Lambda test events

## How It Works

1. The user starts a conversation with the chatbot.
2. Amazon Lex V2 collects three inputs:
   - `TextToTranslate`: The text to translate
   - `SourceLanguage`: The original language
   - `TargetLanguage`: The desired target language
3. Lex invokes the AWS Lambda function.
4. Lambda validates the input and converts language names into language codes.
5. Lambda calls the Amazon Translate API using Boto3.
6. Amazon Translate returns the translated text.
7. Lambda returns the result in the expected Lex V2 response format.
8. The chatbot displays the translated text to the user.

## Example

**User input:**

```text
Text: Guten Morgen
Source language: German
Target language: Turkish
```

**Translation result:**

```text
Günaydın
```

## Implementation Details

### Reusable Translation Logic

The application uses a shared `translate_text()` function for both Amazon Lex requests and direct AWS Lambda invocations.

This reduces duplicated code and improves maintainability.

### Input Validation and Error Handling

The Lambda function handles several error scenarios, including:

- Missing or empty input
- Unsupported language values
- AWS service errors
- Unexpected application errors

For Lex requests, the function returns an appropriate intent state and a user-friendly response.

### Logging and Monitoring

Python's built-in logging module is used to record application events.

Example log messages:

```text
INFO Translation started: de -> tr
INFO Translation completed successfully
```

Execution logs can be inspected through Amazon CloudWatch.

The application avoids logging the original text submitted for translation.

## Testing

The application was manually tested through the AWS Lambda console and Amazon Lex V2.

| Test Case | Expected Result | Status |
|---|---|---|
| Direct Lambda invocation: German to English | Successful translation | Passed |
| Direct Lambda invocation: Empty input | Controlled validation error | Passed |
| Lex V2: German to Turkish | Successful translation | Passed |
| Lex V2: English to French | Successful translation | Passed |
| CloudWatch logging | Application log messages visible | Passed |

These are manual integration and functional checks, not a comprehensive automated test suite.

## Repository Structure

```text
aws-language-translation-bot/
├── lambda_function.py
├── README.md
└── .gitignore
```

Additional architecture and testing documentation may be added as the project evolves.

## Key Learnings

Through this project, I gained hands-on experience with:

- Building a serverless application using AWS services
- Connecting Amazon Lex V2 with AWS Lambda
- Integrating AWS APIs using Python and Boto3
- Configuring IAM permissions for service-to-service communication
- Processing JSON events and returning structured API responses
- Refactoring Python code for maintainability
- Implementing input validation and exception handling
- Troubleshooting and monitoring Lambda executions with CloudWatch

## Future Improvements

Potential next steps include:

- Adding automated unit tests using `pytest`
- Implementing infrastructure as code using AWS SAM or Terraform
- Creating a CI/CD pipeline using GitHub Actions
- Enhancing structured logging and monitoring
- Improving error handling for specific AWS service errors
- Extending supported language options

## Project Status

**Functional prototype** — core translation functionality, input validation, error handling, and CloudWatch logging have been manually verified.

The project is intended for learning, experimentation, and demonstrating practical AWS and Python development skills.
