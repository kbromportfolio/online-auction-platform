# Database Design

The application uses SQLAlchemy and six related tables. `id` is the integer primary key in each table. `CURRENT_TIMESTAMP` is the default for the date/time columns shown below.

| Table | Columns |
| --- | --- |
| `users` | `id`; `username` String(80), required and unique; `email` String(255), required and unique; `password_hash` String(256), required; `created_at` DateTime, required |
| `categories` | `id`; `name` String(80), required and unique; `description` Text, optional |
| `auction_items` | `id`; `title` String(160), required; `description` Text, required; `starting_price` Numeric(10, 2), required; `current_price` Numeric(10, 2), required; `seller_id` Integer, required FK to `users.id`; `category_id` Integer, required FK to `categories.id`; `image_filename` String(255), optional; `end_time` DateTime, required; `created_at` DateTime, required |
| `bids` | `id`; `amount` Numeric(10, 2), required; `bidder_id` Integer, required FK to `users.id`; `auction_item_id` Integer, required FK to `auction_items.id`; `created_at` DateTime, required |
| `sales` | `id`; `auction_item_id` Integer, required unique FK to `auction_items.id`; `buyer_id` Integer, required FK to `users.id`; `final_price` Numeric(10, 2), required; `sold_at` DateTime, required |
| `watchlists` | `id`; `user_id` Integer, required FK to `users.id`; `auction_item_id` Integer, required FK to `auction_items.id`; `created_at` DateTime, required |

## Relationships and Constraints

- A user can sell many auction items, place many bids, make many purchases, and have many watchlist entries.
- A category can contain many auction items. Each auction item has one seller and one category.
- An auction item can have many bids and watchlist entries, and at most one sale.
- A watchlist pair (`user_id`, `auction_item_id`) must be unique.
- Starting prices and bid amounts must be positive; current price must be greater than or equal to starting price; sale final price must be positive.
- Deleting a user cascades to their listed items, bids, purchases, and watchlist entries. Deleting a category referenced by an auction item is restricted.

The schema is created and exercised in tests using an in-memory SQLite database.

