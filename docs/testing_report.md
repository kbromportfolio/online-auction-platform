# Testing Report

## Test coverage

The pytest suite covers:

- User registration, login, logout, password hashing, and protected routes.
- Auction creation, editing, deletion, filtering, listing, and pagination.
- Bid submission, bid amount validation, expired auctions, and self-bidding prevention.
- Watchlist add/remove behavior.
- Sale creation from the highest bid.
- Database constraints and foreign-key behavior.

Run all tests with:

```powershell
python -m pytest -q
```

