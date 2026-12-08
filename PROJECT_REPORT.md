# EcoSphere — Project Report

## 1. Abstract
EcoSphere is a web-based community resource management platform. It brings together resource reporting, pickup requests, reusable-item exchange, surplus-food notices and participation rewards. The platform aims to make community resource flows visible and easier to coordinate.

## 2. Problem
Resources that could be reused or recycled are often discarded because people do not know where to report them, how to arrange collection, or who may need them. Surplus food and reusable goods may remain disconnected from people who can use them. Coordinators also lack one place to monitor community activity.

## 3. Proposed solution
EcoSphere provides a shared platform with member and administrator roles. Members can submit resource reports, request pickups, post exchange/food listings and claim available listings. Green Points encourage participation. Administrators can review reports and update collection status.

## 4. Objectives
- Encourage responsible reporting of recyclable resources.
- Make collection requests easier to coordinate.
- Extend the useful life of goods through exchange.
- Surface surplus-food opportunities for community members.
- Provide a simple view of participation and operational status.

## 5. Modules
1. Authentication: member/admin demo login.
2. Dashboard: community metrics, available listings and recent activity.
3. Resource reporting: category, quantity, unit, location and notes.
4. Pickup scheduling: request a date for a submitted report.
5. Resource exchange: create, browse and claim listings.
6. Food rescue: food-type listings in the same exchange module.
7. Rewards: Green Points and leaderboard.
8. Administration: review reports and mark them collected.
9. API: `/api/stats` returns platform counters as JSON.

## 6. System architecture
Browser (HTML/CSS/JavaScript + Jinja) → Flask routes and business logic → SQLite database.
The browser sends form requests to Flask. Flask validates the submitted values, applies business rules, updates SQLite and renders the resulting page. The statistics API returns JSON for future integrations.

## 7. Database design
- `users`: identity, email, demo password, role and points.
- `reports`: resource category, quantity, unit, location, notes and status.
- `pickups`: report reference, requested date and status.
- `listings`: reusable item/food listing, owner, description, location and availability.
- `activity`: user activity and points earned.

## 8. Main workflows
### Report resource
Member submits category, positive quantity and location. The system saves the report and awards 10 demo points.

### Schedule pickup
Member selects one of their reports and a preferred date. The system creates a pickup request and changes the report status to Pickup scheduled.

### Exchange/food rescue
Member publishes a listing. Another member can claim it. The listing becomes Claimed; the owner receives 15 points and the claimant receives 5 points.

### Admin review
Admin views reports and pickup requests. Admin can mark a report as Collected.

## 9. Testing checklist
- [ ] Member can log in with the demo credentials.
- [ ] Incorrect credentials are rejected.
- [ ] A valid resource report is saved.
- [ ] Empty location and zero quantity are rejected.
- [ ] A member can schedule pickup for their own report.
- [ ] A member cannot claim their own listing.
- [ ] A listing can only be claimed once.
- [ ] Points update after report submission and claiming.
- [ ] Non-admin member cannot open the admin console.
- [ ] Admin can mark a report as collected.
- [ ] `/api/stats` returns JSON.

## 10. Limitations and future work
This is a local academic prototype. It does not connect to real collection teams, certify food safety, verify environmental savings, or provide production-grade identity security. Future work can add hashed passwords, CSRF protection, collector accounts, maps, notifications, image classification, verified handovers and partner integrations.

## 11. Conclusion
EcoSphere demonstrates how a shared digital platform can connect community members and coordinators around resource reuse, reporting and collection. The prototype provides working core workflows and a foundation for future smart-community integrations.
