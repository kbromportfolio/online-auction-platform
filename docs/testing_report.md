# Testing Report

## Final test result

Test run: 23 December 2026

```text
21 passed, 2 warnings
```

The warnings are deprecation warnings from Flask-Markup compatibility code in Flask-WTF and do not cause test failures.

## Automated test coverage

The pytest suite covers:

- User registration, login, logout, password hashing, and protected routes.
- Auction creation, editing, deletion, filtering, listing, and pagination.
- Bid submission, bid amount validation, expired auctions, and self-bidding prevention.
- Watchlist add/remove behavior.
- Sale creation from the highest bid.
- Database constraints and foreign-key behavior.
- Automatic sale creation when an expired auction is requested.
- Custom 404 responses.

Run all tests with:

```powershell
python -m pytest -q
```

## End-to-end workflow validation

The application workflow was validated through automated tests and local browser checks:

1. User registration creates a password-hashed account.
2. Login and logout maintain the expected session state.
3. Authenticated sellers can create, edit, list, view, and delete auctions.
4. Auctions support category, keyword, price filtering, and pagination.
5. Authenticated bidders can place valid bids and view bid history.
6. Invalid bids, expired auctions, and self-bidding are rejected.
7. Watchlist entries can be added, viewed, and removed.
8. Closing an auction creates a sale for the highest bidder.
9. Database relationships and foreign-key constraints are enforced.
10. Security headers are present on application responses.

