
import pytest
from unittest.mock import patch
from botocore.exceptions import ClientError


# Mock the AWS client during module import
with patch("boto3.client"):
    from lambda_function import (
        get_language_code,
        get_slot,
        translate_text,
        lambda_handler
    )


# --------------------------------------------------
# Tests for language code conversion
# --------------------------------------------------

@pytest.mark.parametrize(
    "language, expected_code",
    [
        ("German", "de"),
        ("English", "en"),
        ("Turkish", "tr"),
        ("French", "fr"),
        ("Spanish", "es"),
    ]
)
def test_get_language_code(language, expected_code):
    result = get_language_code(language)
    assert result == expected_code


def test_unsupported_language():
    with pytest.raises(KeyError):
        get_language_code("Italian")


# --------------------------------------------------
# Tests for Amazon Lex slot extraction
# --------------------------------------------------

def test_get_slot_with_valid_value():
    slots = {
        "SourceLanguage": {
            "value": {
                "interpretedValue": "German"
            }
        }
    }

    result = get_slot(slots, "SourceLanguage")

    assert result == "German"


def test_get_slot_missing():
    slots = {
        "SourceLanguage": {
            "value": {
                "interpretedValue": "German"
            }
        }
    }

    result = get_slot(slots, "TargetLanguage")

    assert result is None


def test_get_slot_without_value():
    slots = {
        "SourceLanguage": {
            "value": None
        }
    }

    result = get_slot(slots, "SourceLanguage")

    assert result is None


# --------------------------------------------------
# Tests for Amazon Translate
# --------------------------------------------------

def test_translate_text_success():
    with patch("lambda_function.translate") as mock_translate:
        # Simulate the response from Amazon Translate
        mock_translate.translate_text.return_value = {
            "TranslatedText": "Good morning"
        }

        # Call our real translation function
        result = translate_text("Guten Morgen", "de", "en")

        # Verify the translated result
        assert result == "Good morning"

        # Verify the parameters passed to Amazon Translate
        mock_translate.translate_text.assert_called_once_with(
            Text="Guten Morgen",
            SourceLanguageCode="de",
            TargetLanguageCode="en"
        )


def test_translate_text_empty_input():
    with patch("lambda_function.translate") as mock_translate:
        # Verify that an empty text raises a ValueError
        with pytest.raises(ValueError, match="Missing or empty text"):
            translate_text("", "de", "en")

        # Verify that Amazon Translate was not called
        mock_translate.translate_text.assert_not_called()


def test_translate_text_aws_client_error():
    with patch("lambda_function.translate") as mock_translate:
        # Simulate an AWS AccessDeniedException
        mock_translate.translate_text.side_effect = ClientError(
            error_response={
                "Error": {
                    "Code": "AccessDeniedException",
                    "Message": "Access denied"
                }
            },
            operation_name="TranslateText"
        )

        # Verify that the AWS error is raised
        with pytest.raises(ClientError):
            translate_text("Guten Morgen", "de", "en")

        # Verify the parameters passed to Amazon Translate
        mock_translate.translate_text.assert_called_once_with(
            Text="Guten Morgen",
            SourceLanguageCode="de",
            TargetLanguageCode="en"
        )


# --------------------------------------------------
# Tests for direct AWS Lambda invocations
# --------------------------------------------------

def test_lambda_handler_aws_client_error():
    event = {
        "text": "Guten Morgen",
        "source_language": "de",
        "target_language": "en"
    }

    with patch("lambda_function.translate") as mock_translate:
        # Simulate an AWS AccessDeniedException
        mock_translate.translate_text.side_effect = ClientError(
            error_response={
                "Error": {
                    "Code": "AccessDeniedException",
                    "Message": "Access denied"
                }
            },
            operation_name="TranslateText"
        )

        # Call the Lambda handler
        response = lambda_handler(event, None)

        # Verify the error response
        assert response["statusCode"] == 502
        assert response["error"] == (
            "Sorry, the translation could not be completed."
        )

        # Verify that the AWS operation was attempted once
        mock_translate.translate_text.assert_called_once()


def test_lambda_handler_success():
    event = {
        "text": "Guten Morgen",
        "source_language": "de",
        "target_language": "en"
    }

    with patch("lambda_function.translate") as mock_translate:
        # Simulate a successful Amazon Translate response
        mock_translate.translate_text.return_value = {
            "TranslatedText": "Good morning"
        }

        # Call the Lambda handler
        response = lambda_handler(event, None)

        # Verify the successful response
        assert response["statusCode"] == 200
        assert response["translated_text"] == "Good morning"

        # Verify the AWS API parameters
        mock_translate.translate_text.assert_called_once_with(
            Text="Guten Morgen",
            SourceLanguageCode="de",
            TargetLanguageCode="en"
        )


# --------------------------------------------------
# Tests for Amazon Lex V2 invocations
# --------------------------------------------------

def test_lambda_handler_lex_success():
    event = {
        "sessionState": {
            "sessionAttributes": {},
            "intent": {
                "name": "TranslateText",
                "slots": {
                    "TextToTranslate": {
                        "value": {
                            "interpretedValue": "Guten Morgen"
                        }
                    },
                    "SourceLanguage": {
                        "value": {
                            "interpretedValue": "German"
                        }
                    },
                    "TargetLanguage": {
                        "value": {
                            "interpretedValue": "English"
                        }
                    }
                }
            }
        }
    }

    with patch("lambda_function.translate") as mock_translate:
        # Simulate a successful Amazon Translate response
        mock_translate.translate_text.return_value = {
            "TranslatedText": "Good morning"
        }

        # Simulate an Amazon Lex V2 invocation
        response = lambda_handler(event, None)

        # Verify the Amazon Lex response
        assert response["sessionState"]["intent"]["name"] == "TranslateText"
        assert response["sessionState"]["intent"]["state"] == "Fulfilled"
        assert response["sessionState"]["dialogAction"]["type"] == "Close"
        assert response["messages"][0]["content"] == "Good morning"

        # Verify the AWS Translate API call
        mock_translate.translate_text.assert_called_once_with(
            Text="Guten Morgen",
            SourceLanguageCode="de",
            TargetLanguageCode="en"
        )
