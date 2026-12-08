# EcoSphere — Build Smarter Ecosystems

EcoSphere is a full-stack community resource management prototype. It connects resource reporting, pickup scheduling, reuse/exchange listings, surplus-food rescue, community rewards and an admin operations dashboard.

## Features
- Demo member and administrator login
- Resource/waste reporting with quantity, category, location and notes
- Pickup scheduling against a submitted report
- Community listings for reusable items and surplus food
- Claiming listings with Green Points rewards
- Community leaderboard
- Admin dashboard to review reports and mark them collected
- SQLite database (created automatically)
- JSON statistics endpoint at `/api/stats`
- Responsive desktop/mobile interface

## Technology
- Python 3 + Flask
- SQLite
- HTML5, CSS3 and vanilla JavaScript
- Jinja templates

## Run locally
1. Install Python 3.10 or newer.
2. Extract this ZIP and open a terminal in the `ecosphere_project` folder.
3. Create and activate a virtual environment (recommended).

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.

The database `ecosphere.db` and demo records are initialized automatically on first run.

## Demo accounts
| Role | Email | Password |
|---|---|---|
| Member | maitrali@demo.com | demo123 |
| Member | aarav@demo.com | demo123 |
| Admin | admin@ecosphere.com | admin123 |

## Suggested demo flow
1. Sign in as the member.
2. Submit a resource report.
3. Schedule a pickup for that report.
4. Open Resource Exchange and publish an item or surplus-food listing.
5. Sign in using the second member account in a private/incognito browser and claim the listing.
6. Open the leaderboard to show points.
7. Sign in as admin and mark a report collected.

## Green Points in this prototype
- 10 points: submitting a resource report
- 15 points: your listing is claimed
- 5 points: claiming another member's listing

## Important prototype limitations
- Pickup scheduling records a request; it does not dispatch a real collection vehicle.
- Food listings are community notices, not food-safety certification. Users must verify freshness, allergens, packaging and safe handover.
- Login credentials are demo-only and stored as plain text to keep the learning prototype simple. Before any public deployment, use password hashing, CSRF protection, secure session settings, input moderation, authorization tests, backups and HTTPS.
- Green Point rewards are a demonstration rule, not verified environmental impact calculations.
- No real payment, GPS tracking, push notifications or third-party municipal integrations are included.

## Project structure
```text
ecosphere_project/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── report.html
│   ├── pickup.html
│   ├── exchange.html
│   ├── leaderboard.html
│   └── admin.html
└── static/
    ├── app.js
    └── style.css
```

## Academic project abstract
EcoSphere is a community-centred digital platform designed to improve resource circulation within a campus or residential ecosystem. The system provides a shared interface for reporting recyclable resources, requesting collection, exchanging reusable goods and notifying the community about surplus food. A points-based participation mechanism encourages responsible actions, while an administrative dashboard helps coordinators monitor reports and collection status. The prototype demonstrates how a connected software platform can support reuse, waste awareness and community coordination.

## Future scope
- QR codes for verified handovers
- Image-assisted waste category suggestions
- Map-based pickup routes and location verification
- Notification integration
- Role-based collector/coordinator accounts
- Environmental impact estimates using locally validated conversion factors
- Municipal and recycling-partner integrations
