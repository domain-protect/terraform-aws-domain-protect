from assertpy import assert_that

from utils.utils_requests import cloudfront_s3_fixed
from utils.utils_requests import get_bucket_name


def test_cloudfront_s3_fixed(requests_mock):
    requests_mock.get(
        "https://example.com",
        text="some text",
        status_code=200,
    )

    result = cloudfront_s3_fixed("example.com")

    assert_that(result).is_true()


def test_cloudfront_s3_not_fixed(requests_mock):
    requests_mock.get(
        "https://example.com",
        text="<Code>NotFound</Code>",
        status_code=404,
    )

    result = cloudfront_s3_fixed("example.com")

    assert_that(result).is_false()


def test_get_bucket_name_xml(requests_mock):
    requests_mock.get(
        "https://example.com",
        text="<BucketName>my-bucket</BucketName>",
        status_code=200,
    )

    result = get_bucket_name("example.com")

    assert_that(result).is_equal_to("my-bucket")


def test_get_bucket_name_xml_without_closing_tag(requests_mock):
    # a truncated or malformed response from an untrusted takeover target
    # contains the opening marker but no closing tag, so the regex does not match
    requests_mock.get(
        "https://example.com",
        text="<BucketName>my-bucket",
        status_code=200,
    )
    requests_mock.get(
        "http://example.com",
        text="<BucketName>my-bucket",
        status_code=200,
    )

    result = get_bucket_name("example.com")

    assert_that(result).is_none()


def test_get_bucket_name_cloudfront_without_list_item(requests_mock):
    requests_mock.get(
        "https://example.com",
        text="BucketName: my-bucket",
        status_code=200,
    )
    requests_mock.get(
        "http://example.com",
        text="BucketName: my-bucket",
        status_code=200,
    )

    result = get_bucket_name("example.com")

    assert_that(result).is_none()
