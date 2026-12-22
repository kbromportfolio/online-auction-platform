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
I implemented bidding functionality with validation, a watchlist feature for users to track auctions, and transaction handling for completed sales. Users can place bids, view their watchlist, and receive notifications for outbid events.

**Deliverables completed:** Bidding system, watchlist management, and transaction handling.

### Day 9 — Frontend Development, Testing and Security

I completed the responsive frontend with consistent navigation, auction cards, forms, account views, and watchlist/bidding interfaces. I added security headers, hardened production startup, retained CSRF protection, password hashing, secure cookie configuration, and access controls.

**Deliverables completed:** Responsive user interface, automated test coverage, and security review.

