def test_home_page_displays_welcome_message(app):
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"Online Auction Platform" in response.data


def test_home_page_includes_stylesheet(app):
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"/static/css/styles.css" in response.data


def test_security_headers_are_present(app):
    response = app.test_client().get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_missing_page_uses_custom_404(app):
    response = app.test_client().get("/missing-page")

    assert response.status_code == 404
    assert b"Page not found" in response.data
