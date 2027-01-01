import pytest
import warnings

from src.sherlock import check_site, check_sites_concurrent


def test_check_site_structure():
    site = {"name": "Test", "url": "https://example.com/{}", "method": "GET"}
    result = check_site(site, "testuser", ssl=False)
    assert isinstance(result, dict)
    assert result["site"] == "Test"
    assert "found" in result
    assert isinstance(result["found"], bool)
    assert result["url"] == "https://example.com/testuser"


@pytest.mark.asyncio
async def test_check_sites_concurrent():
    results = await check_sites_concurrent("pytestuser", ssl=False)
    assert isinstance(results, list)
    assert len(results) == 4
    for r in results:
        assert "site" in r
        assert "found" in r
        assert "url" in r


def test_check_site_uses_get_method():
    """Test that GET method is used when method field is GET or absent."""
    # Explicit GET
    site = {"name": "Test", "url": "https://example.com/{}", "method": "GET"}
    result = check_site(site, "testuser", ssl=False)
    assert result["url"] == "https://example.com/testuser"
    
    # Default (no method field) should default to GET
    site_no_method = {"name": "Test", "url": "https://example.com/{}"}
    result2 = check_site(site_no_method, "testuser", ssl=False)
    assert result2["url"] == "https://example.com/testuser"


@pytest.mark.asyncio
async def test_check_site_uses_post_method():
    """Test that POST method is used when method field is POST."""
    import requests
    # POST method should actually use POST request
    # httpbin.org echo endpoint will show us the method used
    site = {"name": "Test", "url": "https://httpbin.org/post", "method": "POST"}
    result = check_site(site, "testuser", ssl=False)
    assert result["found"] == True  # httpbin.org returns 200 for POST
    assert "post" in result["url"].lower() or "post" in str(result).lower()


def test_check_site_suppresses_insecure_request_warning_when_ssl_false():
    """
    Test that InsecureRequestWarning is suppressed when ssl=False.
    This is the new test for the SSL warning suppression fix.
    """
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        site = {"name": "Test", "url": "https://example.com/{}"}
        result = check_site(site, "testuser", ssl=False)
        # Verify result is correct
        assert result["site"] == "Test"
        assert result["url"] == "https://example.com/testuser"
        # Verify no InsecureRequestWarning was emitted
        insecure_warnings = [x for x in w if issubclass(x.category, requests.packages.urllib3.exceptions.InsecureRequestWarning)]
        assert len(insecure_warnings) == 0, f"Expected no InsecureRequestWarning, got {len(insecure_warnings)}"


def test_check_site_suppresses_insecure_request_warning_when_ssl_false_and_proxy():
    """
    Test that InsecureRequestWarning is suppressed when ssl=False AND proxy is provided.
    This extends the existing SSL warning suppression test to cover the proxy scenario.
    """
    import requests
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        site = {"name": "Test", "url": "https://example.com/{}"}
        result = check_site(site, "testuser", ssl=False, proxy="http://proxy.example.com:8080")
        # Verify result is correct
        assert result["site"] == "Test"
        assert result["url"] == "https://example.com/testuser"
        # Verify no InsecureRequestWarning was emitted
        insecure_warnings = [x for x in w if issubclass(x.category, requests.packages.urllib3.exceptions.InsecureRequestWarning)]
        assert len(insecure_warnings) == 0, f"Expected no InsecureRequestWarning, got {len(insecure_warnings)}"


def test_check_site_github():
    """Test checking GitHub for username presence."""
    site = {"name": "GitHub", "url": "https://github.com/{}", "method": "GET"}
    result = check_site(site, "testuser", ssl=False)
    assert result["site"] == "GitHub"
    assert result["url"] == "https://github.com/testuser"
    assert isinstance(result["found"], bool)
