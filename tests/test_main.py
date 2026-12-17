def test_home_page_displays_welcome_message(app):
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"Online Auction Platform" in response.data
