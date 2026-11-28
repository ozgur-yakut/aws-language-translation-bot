
import logging

import boto3
from botocore.exceptions import BotoCoreError, ClientError


# Configure logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Initialize the Amazon Translate client
translate = boto3.client(
    "translate",
    region_name="eu-central-1"
)

# Map supported language names to language codes
LANGUAGES = {
    "english": "en",
    "german": "de",
    "turkish": "tr",
    "french": "fr",
    "spanish": "es"
}


def get_slot(slots, name):
    """Extract the interpreted value of an Amazon Lex slot."""
    slot = slots.get(name)

    if not slot:
        return None

    value = slot.get("value") or {}
    return value.get("interpretedValue")


def get_language_code(language):
    """Convert a language name to its corresponding language code."""
    return LANGUAGES[language.strip().lower()]


def translate_text(text, source_code, target_code):
    """Translate text using Amazon Translate."""

    # Validate the input text
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Missing or empty text")

    # Validate the language codes
    supported_codes = set(LANGUAGES.values())

    if (
        source_code not in supported_codes
        or target_code not in supported_codes
    ):
        raise ValueError("Unsupported language code")

    # Log the translation request without exposing user text
    logger.info(
        "Translation started: %s -> %s",
        source_code,
        target_code
    )

    # Call the Amazon Translate API
    result = translate.translate_text(
        Text=text,
        SourceLanguageCode=source_code,
        TargetLanguageCode=target_code
    )

    logger.info("Translation completed successfully")

    return result["TranslatedText"]


def build_lex_response(session, intent_name, message, state):
    """Build a response in the Amazon Lex V2 format."""

    return {
        "sessionState": {
            "sessionAttributes": session.get(
                "sessionAttributes"
            ) or {},
            "dialogAction": {
                "type": "Close"
            },
            "intent": {
                "name": intent_name,
                "state": state
            }
        },
        "messages": [
            {
                "contentType": "PlainText",
                "content": message
            }
        ]
    }


def lambda_handler(event, context):
    """Handle Amazon Lex V2 requests and direct Lambda invocations."""

    # Determine whether the request originates from Amazon Lex
    is_lex = "sessionState" in event

    # Extract input data based on the invocation type
    if is_lex:
        session = event["sessionState"]
        intent = session["intent"]
        slots = intent.get("slots") or {}

        text = get_slot(slots, "TextToTranslate")
        source = get_slot(slots, "SourceLanguage")
        target = get_slot(slots, "TargetLanguage")

    else:
        # Extract parameters from a direct Lambda invocation
        text = event.get("text", "")
        source = event.get("source_language", "de")
        target = event.get("target_language", "en")

    # Process the translation request and handle errors
    try:
        if not text or not source or not target:
            raise ValueError("Missing translation information")

        # Convert language names to codes for Lex requests
        if is_lex:
            source_code = get_language_code(source)
            target_code = get_language_code(target)
        else:
            source_code = source
            target_code = target

        # Perform the translation using the shared function
        message = translate_text(
            text,
            source_code,
            target_code
        )

        state = "Fulfilled"
        status_code = 200

    except ValueError:
        logger.warning("Invalid or missing translation input")
        message = "Please provide valid translation information."
        state = "Failed"
        status_code = 400

    except KeyError:
        logger.warning("Unsupported language value")
        message = "Please select a supported language."
        state = "Failed"
        status_code = 400

    except ClientError as error:
        # Log the AWS error code without exposing sensitive data
        error_code = error.response.get(
            "Error", {}
        ).get("Code", "Unknown")

        logger.error(
            "Amazon Translate request failed: %s",
            error_code
        )

        message = "Sorry, the translation could not be completed."
        state = "Failed"
        status_code = 502

    except BotoCoreError:
        logger.error("AWS SDK communication error")
        message = "Sorry, a technical error occurred."
        state = "Failed"
        status_code = 502

    except Exception:
        logger.error("Unexpected translation error")
        message = "Sorry, an unexpected error occurred."
        state = "Failed"
        status_code = 500

    # Return the response in the Amazon Lex V2 format
    if is_lex:
        return build_lex_response(
            session,
            intent["name"],
            message,
            state
        )

    # Return the result for direct Lambda invocations
    if state == "Fulfilled":
        return {
            "statusCode": 200,
            "translated_text": message
        }

    # Return an error response for failed direct invocations
    return {
        "statusCode": status_code,
        "error": message
    }
