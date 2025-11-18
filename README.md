# Creator Revenue Tracker

A comprehensive platform for tracking, analyzing, and optimizing all revenue streams across YouTube and TikTok including ads, sponsorships, affiliates, merchandise, and memberships.

## Features

### Unified Revenue Dashboard
- All income sources in one view
- Real-time and historical earnings
- Platform breakdown (YouTube AdSense, TikTok Creator Fund, etc.)
- Revenue per video/content piece
- Period comparisons

### Ad Revenue Analytics
- RPM and CPM tracking by video
- Revenue by traffic source
- Geographic revenue breakdown
- Seasonal trend analysis

### Sponsorship Management
- Deal pipeline (pitched, negotiating, confirmed, completed)
- Contract storage and tracking
- Deliverable checklist per deal
- Payment milestone tracking
- Rate card generator based on metrics
- Invoice generation

### Affiliate Marketing Tracker
- Multi-program dashboard (Amazon, Impact, ShareASale, etc.)
- Link performance by video
- Click and conversion tracking
- Commission forecasting
- Product performance ranking

### Membership & Subscription Analytics
- YouTube Memberships tracking
- Patreon/Ko-fi integration
- Churn rate analysis
- Tier performance breakdown
- Member lifetime value

### Merchandise Sales
- Store platform integrations (Shopify, Spring, etc.)
- Product performance by video mention
- Inventory alerts
- Profit margin calculation
- Geographic sales distribution

### Financial Planning Tools
- Revenue forecasting
- Expense tracking
- Profit and loss statements
- Cash flow projections
- Tax-ready exports

## Tech Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with OAuth2
- **Migrations**: Alembic

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Data Fetching**: TanStack Query
- **Charts**: Recharts
- **Build Tool**: Vite

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL 13+
- Redis (optional, for caching)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```

5. Set up the database:
   ```bash
   # Create database
   createdb creator_revenue

   # Run migrations
   alembic upgrade head
   ```

6. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`. API documentation is at `http://localhost:8000/docs`.

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:3000`.

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token

### Dashboard
- `GET /api/v1/dashboard/summary` - Get revenue summary
- `GET /api/v1/dashboard/trends` - Get revenue trends
- `GET /api/v1/dashboard/top-content` - Get top earning content

### Revenue
- `GET /api/v1/revenue/` - List revenue entries
- `POST /api/v1/revenue/` - Create revenue entry
- `POST /api/v1/revenue/sync/youtube` - Sync YouTube AdSense

### Sponsorships
- `GET /api/v1/sponsorships/` - List deals
- `POST /api/v1/sponsorships/` - Create deal
- `PUT /api/v1/sponsorships/{id}` - Update deal
- `GET /api/v1/sponsorships/calculate-rate` - Get suggested rates

### Affiliates
- `GET /api/v1/affiliates/programs` - List programs
- `POST /api/v1/affiliates/links` - Create tracking link
- `GET /api/v1/affiliates/summary` - Get performance summary

### Merchandise
- `GET /api/v1/merchandise/products` - List products
- `POST /api/v1/merchandise/sales` - Record sale
- `GET /api/v1/merchandise/analytics/profit` - Get profit analysis

### Memberships
- `GET /api/v1/memberships/` - List memberships
- `GET /api/v1/memberships/{id}/analytics` - Get tier analytics
- `GET /api/v1/memberships/{id}/churn` - Get churn analysis

### Financial
- `GET /api/v1/financial/expenses` - List expenses
- `POST /api/v1/financial/invoices` - Create invoice
- `GET /api/v1/financial/profit-loss` - Get P&L report
- `GET /api/v1/financial/tax-summary` - Get tax summary
- `GET /api/v1/financial/cash-flow` - Get cash flow projection

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/      # API route handlers
│   │   ├── core/               # Config, security, database
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   └── main.py             # FastAPI application
│   ├── alembic/                # Database migrations
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/         # Reusable components
    │   ├── pages/              # Page components
    │   ├── services/           # API services
    │   ├── hooks/              # Custom hooks
    │   └── styles/             # Global styles
    ├── package.json
    └── vite.config.ts
```

## Environment Variables

### Backend
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret key
- `YOUTUBE_CLIENT_ID` - YouTube API credentials
- `YOUTUBE_CLIENT_SECRET` - YouTube API credentials
- `TIKTOK_CLIENT_KEY` - TikTok API credentials
- `TIKTOK_CLIENT_SECRET` - TikTok API credentials

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details
