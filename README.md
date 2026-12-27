
# AWS Language Translation Bot

A serverless, conversational language translation chatbot built with **Amazon Lex V2, AWS Lambda, Amazon Translate, and Python**.

This project was developed as a hands-on exercise to explore AWS cloud services, serverless application development, API integration, IAM permissions, automated testing, CI/CD, and application monitoring.

The repository demonstrates a working translation application together with automated tests and a securely authenticated GitHub Actions deployment workflow.

## Project Overview

The chatbot allows users to translate text between supported languages through a conversational interface.

Amazon Lex V2 collects the user's text, source language, and target language. An AWS Lambda function written in Python processes the request and calls Amazon Translate through the Boto3 SDK.

The translated text is returned to the user through Amazon Lex. The Lambda function also supports direct test invocations without Lex.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend application logic |
| Amazon Lex V2 | Conversational interface and slot collection |
| AWS Lambda | Serverless backend execution |
| Amazon Translate | Machine translation service |
| Boto3 | AWS SDK for Python |
| AWS IAM | Access control, execution roles, and least-privilege deployment permissions |
| AWS Security Token Service (STS) | Temporary AWS credentials through role assumption |
| OpenID Connect (OIDC) | Secure authentication between GitHub Actions and AWS |
| Amazon CloudWatch | Execution logging and troubleshooting |
| pytest | Automated unit tests |
| GitHub Actions | Continuous integration and manually triggered deployment |
| GitHub | Source control and project documentation |
| AWS CLI | Updating the deployed Lambda function |

## Architecture

![AWS Language Translation Bot Architecture](architecture/architecture-diagram.png)

The application follows a serverless architecture:

- **Amazon Lex V2** collects user input through a conversational interface.
- **AWS Lambda** validates inputs, processes requests using Python and Boto3, and prepares responses.
- **Amazon Translate** performs machine translation.
- **Amazon CloudWatch** provides Lambda execution logs and monitoring.
- **AWS IAM** controls permissions, including Lambda's access to Amazon Translate.

The GitHub Actions CI/CD workflows support the development and deployment process. They are separate from the application's runtime request flow: GitHub Actions runs tests and deploys Lambda code, while OIDC and AWS STS provide temporary credentials for that deployment.

## Features

- Conversational text translation using Amazon Lex V2
- Support for English, German, Turkish, French, and Spanish
- Serverless Python backend
- Amazon Translate integration using Boto3
- Reusable translation function to reduce code duplication
- Input validation and exception handling
- Application logging with Python's `logging` module
- Error handling without logging the user's original translation text
- Support for both Lex V2 requests and direct Lambda test events
- Automated unit tests with pytest
- GitHub Actions CI on pushes and pull requests
- Manually triggered deployment to AWS Lambda
- Secure GitHub-to-AWS authentication using OIDC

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

The Lambda function handles several scenarios, including:

- Missing or empty input
- Unsupported language values
- AWS service errors
- Unexpected application errors

For Lex requests, the function returns an appropriate intent state and a user-friendly response.

### Logging and Monitoring

Python's built-in logging module records application events.

Example log messages:

```text
INFO Translation started: de -> tr
INFO Translation completed successfully
```

Execution logs can be inspected through Amazon CloudWatch. The application avoids logging the original text submitted for translation.

### IAM Permissions

The Lambda **execution role** permits calls to Amazon Translate using `translate:TranslateText` and supports writing execution logs to CloudWatch.

A separate **GitHub Actions deployment role** is used to update the Lambda function. This separation keeps runtime permissions distinct from deployment permissions.

## Testing

The application has been tested using both automated unit tests and manual functional and integration checks.

### Automated Unit Tests

The project includes **15 automated pytest test cases**, covering:

- Language name to language code conversion
- Unsupported language handling
- Amazon Lex V2 slot extraction, including missing values
- Successful translation responses
- Empty input validation
- AWS client error handling
- Direct Lambda invocations
- Amazon Lex V2 event processing

AWS Translate calls are mocked during unit testing, so these tests do not require live AWS service requests.

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the tests:

```bash
python -m pytest -v
```

**Verified local result: 15 passed.** The tests also run in GitHub Actions CI and before each manually triggered deployment.

### Manual Integration and Functional Testing

The application was also tested through AWS Lambda and Amazon Lex V2.

| Test Case | Expected Result | Status |
|---|---|---|
| Direct Lambda invocation: German to English | Successful translation | Passed |
| Direct Lambda invocation: Empty input | Controlled validation error | Passed |
| Lex V2: German to Turkish | Successful translation | Passed |
| Lex V2: English to French | Successful translation | Passed |
| CloudWatch logging | Application log messages visible | Passed |
| Lambda invocation after GitHub Actions deployment | Successful translation | Passed |

For detailed manual scenarios, inputs, and results, see [Test Cases](tests/test-cases.md).

**Post-deployment check:** A direct Lambda invocation translated `Guten Morgen, wie geht es dir?` into `Good morning, how are you?` and returned `statusCode: 200`.

## CI/CD Pipeline

This project uses two GitHub Actions workflows: automatic **continuous integration (CI)** and **manually triggered continuous deployment (CD)**.

### Continuous Integration (CI)

Workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

The CI workflow runs on pushes and pull requests targeting `main` and:

1. Checks out the repository.
2. Sets up Python 3.13.
3. Installs the development dependencies.
4. Runs the pytest test suite.

The CI workflow has run successfully with all 15 tests passing.

### Continuous Deployment (CD)

Workflow: [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml)

The deployment workflow uses `workflow_dispatch`, so it must be started manually in GitHub Actions. A push to `main` alone does **not** deploy code.

When triggered, the workflow:

1. Checks out the repository.
2. Sets up Python 3.13 and installs test dependencies.
3. Runs all automated tests; a failed test stops the job before deployment.
4. Packages `lambda_function.py` into `lambda.zip`.
5. Authenticates with AWS through OIDC and an IAM role.
6. Checks its AWS identity using `aws sts get-caller-identity`.
7. Updates the existing `LanguageTranslationFunction` in `eu-central-1` (Frankfurt).

The update command is:

```bash
aws lambda update-function-code \
  --function-name LanguageTranslationFunction \
  --zip-file fileb://lambda.zip
```

The ZIP archive contains `lambda_function.py` at its root, matching the Lambda handler setting `lambda_function.lambda_handler`.

**Verified result:** The manual deployment workflow completed successfully. The deployed Lambda function was subsequently tested in the AWS console and returned a correct translation.

### Secure AWS Authentication with OIDC

GitHub Actions authenticates with AWS using **OpenID Connect (OIDC)** rather than storing long-lived AWS access keys as repository secrets.

The dedicated IAM deployment role, `GitHubActions-TranslationBot-DeployRole`, is configured with:

- A trust policy restricting role assumption to the intended GitHub repository and the `main` branch
- GitHub OIDC identity checks through the token's audience (`aud`) and subject (`sub`) claims
- A permissions policy allowing only `lambda:GetFunction` and `lambda:UpdateFunctionCode` on the target Lambda function

AWS STS issues temporary credentials after successful role assumption. The workflow verified its assumed role with `aws sts get-caller-identity`.

This applies the principle of **least privilege** and keeps deployment permissions separate from the Lambda execution role.

### How to Run a Manual Deployment

1. Push the intended code to the `main` branch.
2. Open the repository's **Actions** tab.
3. Select **AWS Translation Bot CD**.
4. Click **Run workflow** and select `main`.
5. Start the workflow and inspect the logs.
6. Confirm that the Lambda update has completed successfully.
7. Test the updated Lambda function in AWS.

The deployment updates an existing function and does not create a new Lambda function.

## Repository Structure

```text
aws-language-translation-bot/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── architecture/
│   ├── architecture-diagram.png
│   └── README.md
├── tests/
│   ├── test-cases.md
│   └── test_lambda_function.py
├── lambda_function.py
├── requirements-dev.txt
├── README.md
└── .gitignore
```

## Key Learnings

Through this project, I gained hands-on experience with:

- Building a serverless application using AWS services
- Connecting Amazon Lex V2 with AWS Lambda
- Integrating AWS APIs using Python and Boto3
- Configuring IAM permissions for service-to-service communication
- Processing JSON events and returning structured responses
- Refactoring Python code for maintainability
- Implementing input validation and exception handling
- Troubleshooting Lambda executions with CloudWatch
- Writing automated unit tests with pytest and mocked AWS service calls
- Building CI workflows with GitHub Actions
- Implementing a manually triggered Lambda deployment workflow
- Packaging Python code for AWS Lambda
- Configuring GitHub-to-AWS authentication using OIDC and AWS STS
- Understanding IAM trust policies and permissions policies
- Applying least-privilege access principles
- Verifying application behavior after deployment

## Future Improvements

Potential next steps include:

- Managing AWS infrastructure as code using AWS SAM or Terraform
- Improving structured logging and monitoring
- Extending automated integration testing
- Packaging Python dependencies explicitly for deployments
- Adding stronger deployment verification and release controls
- Enhancing handling of specific AWS service errors
- Extending supported language options

## Project Status

**Functional serverless prototype with automated CI and manually triggered CD.**

The chatbot's translation functionality has been verified through manual AWS integration tests and 15 automated pytest tests. The GitHub Actions CI workflow runs tests on code changes, and a separate manually triggered CD workflow deploys updates to an existing Lambda function through OIDC-authenticated AWS access.

The deployment workflow has been successfully executed and the Lambda function verified with a successful post-deployment translation test.

This is a hands-on learning and portfolio project demonstrating practical AWS, Python, test automation, IAM, and CI/CD concepts.
