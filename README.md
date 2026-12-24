# Online Auction Platform

A Flask-based online auction platform project.

## Running the App

In PowerShell, from the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
python .\run.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. Stop the development server with `Ctrl+C`.

## Completed Project Activities

### Day 1 — Project Initiation and Planning

I defined the project aim and objectives, identified the problem the platform will solve, set its scope and boundaries, identified target users and roles, and established success criteria.

**Deliverables completed:** Project proposal, objectives, scope, and initial project plan.

### Day 2 — Requirements Analysis and System Design

I defined the functional and non-functional requirements, identified user journeys, designed system workflows, planned application pages and navigation, and created the initial database design.

**Deliverables completed:** Requirements specification, user workflows, and system design.

### Day 3 — GitHub Setup and Application Architecture

I set up the GitHub repository, created and activated a Python virtual environment, installed the required dependencies, established the Flask application structure, created the project folders and modules, and configured the application settings.

**Deliverables completed:** GitHub repository, Flask project structure, and development environment.

### Day 4 — Database Design and Implementation

I designed the database tables, created the User, AuctionItem, Category, Bid, Sale, and Watchlist models, defined their relationships and foreign keys, configured SQLAlchemy, and tested the schema using SQLite.

**Deliverables completed:** Database schema, six models, and database tests.

### Day 5 — User Registration and Authentication

I built registration and login forms, added password hashing and account creation, configured Flask-Login sessions, added CSRF-protected logout and a login-required account page, and tested the authentication flows.

**Deliverables completed:** Working user authentication and access control.

The app generates a random session secret when `SECRET_KEY` is not set. Configure a stable, private `SECRET_KEY` in the environment for persistent sessions, especially in production.

### Day 6 — Auction Creation and Item Management

I implemented auction creation and editing for authenticated sellers, category selection and filtering, image uploads with file-type and size validation, auction listing and detail pages, seller management, and protected delete/edit actions.

**Deliverables completed:** Auction creation form, category support, validated image uploads, auction listings and details, and seller item management.

### Day 7 — Search, Filtering and Pagination

I added keyword and category filtering to auction listings, plus minimum and maximum current-price filters. Listing results are paginated in groups of 10 with previous/next navigation that preserves the active search and filters.

**Deliverables completed:** Search functionality, category and price filters, and paginated auction listings.

### Day 8 — Bidding, Watchlist and Transaction Features
I implemented bidding functionality with validation, a watchlist feature for users to track auctions, and transaction handling for completed sales. Users can place bids and view their watchlist.

**Deliverables completed:** Bidding system, watchlist management, and transaction handling.

### Day 9 — Frontend Development, Testing and Security

I completed the responsive frontend with consistent navigation, auction cards, forms, account views, and watchlist/bidding interfaces. I added security headers, hardened production startup, retained CSRF protection, password hashing, secure cookie configuration, and access controls.

**Deliverables completed:** Responsive user interface, automated test coverage, and security review.

### Day 10 — Documentation, Final Testing 

The final application was tested end-to-end and the project documentation was completed.

- Installation and setup instructions are provided below.
- Main features and database design are documented.
- The complete automated pytest suite passes.
- Screenshots from the working application are stored in `screenshots/`.

## Installation and Setup

### Requirements

- Windows 10 or later
- Python 3.10 or later
- PowerShell

### 1. Clone the repository

```powershell
git clone https://github.com/kbromportfolio/online-auction-platform.git
cd online-auction-platform
```

### 2. Create and activate a virtual environment

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, allow scripts for the current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Configure the application

The application uses SQLite by default. An optional environment configuration can be used:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-secret"
$env:DATABASE_URL = "sqlite:///auction.db"
$env:SESSION_COOKIE_SECURE = "false"
```

For production, set `SECRET_KEY` to a stable private value, set `SESSION_COOKIE_SECURE=true`, and use a production-ready database and HTTPS server.

### 4. Initialize and run

```powershell
python .\run.py
```

Open <http://127.0.0.1:5000>. The SQLite database is created at `instance/auction.db` when the application initializes.

## Application Features

- Account registration and login with hashed passwords and Flask-Login sessions.
- CSRF protection and seller/user authorization checks.
- Create, edit, delete, list, search, filter, and paginate auctions.
- Category-based auction organization.
- Auction image upload with file-type and size validation.
- Bid submission with active-auction, positive-amount, low-bid, and self-bidding checks.
- Automatic sale creation for expired auctions that have bids.
- Watchlist add/remove actions and watchlist viewing.
- Auction closing, bid history, sale creation, and sales history.
- Responsive pages for registration, login, account, auctions, bids, watchlist, and sales.
- Security response headers and secure cookie configuration options.

## Usage Workflow

1. Register a seller account.
2. Sign in and create an auction with a title, description, starting price, category, and optional image.
3. Sign out and register or sign in as a bidder.
4. Browse or search auctions and open an auction detail page.
5. Place a valid bid or add the auction to the watchlist.
6. Sign in as the seller and close the auction.
7. Review the sale and bid history from the account features.

## Testing

Run the complete test suite:

```powershell
python -m pytest -q
```

The suite covers registration and authentication, auction lifecycle operations, search and pagination, bidding and sales, watchlists, database constraints, and security headers.

See [testing report](docs/testing_report.md) and [database design](docs/database_design.md) for details.

## Screenshots

Application screenshots are available in [`screenshots/`](screenshots/):

- `home.png` - Home page
- `auctions.png` - Auction listing and filters
- `auction-detail.png` - Auction detail and bid history
- `register.png` - Registration page
- `login.png` - Login page
- `account.png` - Authenticated account page
- `auction-create.png` - Auction creation form
- `watchlist-empty.png` - Empty watchlist page
- `purchases-sales.png` - Purchases and sales page

