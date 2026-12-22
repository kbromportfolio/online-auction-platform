# Security Review

## Controls

- Flask-WTF CSRF protection is enabled for state-changing forms.
- Passwords are stored as Werkzeug password hashes, never as plaintext.
- Login-required routes protect account, bidding, watchlist, sales, and auction management actions.
- Auction edit/delete and sale-close actions verify ownership.
- Bids verify positive amounts, higher-than-current prices, expiration, existing sales, and self-bidding.
- Uploaded filenames are secured and restricted to supported image types and a 5 MB size limit.
- SQLAlchemy relationships and database foreign-key constraints protect persisted data.
- Security headers include CSP, `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy`.
- Session cookies are HTTP-only and SameSite=Lax; HTTPS deployments may enable `SESSION_COOKIE_SECURE=true`.

## Deployment recommendation

Set a stable, private `SECRET_KEY` and enable `SESSION_COOKIE_SECURE=true` behind HTTPS in production.

