# Wiremit Money Transfer API

A money transfer application built using FastAPI, PostgreSQL and React. The project demonstrates customer registration, recipient management, transfer processing, fee calculation and transfer history.

## 1. Technologies Used

**Backend**
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL

**Frontend**
- React
- Vite
- JavaScript
- CSS

**Development and Deployment**
- Docker
- Docker Compose
- Pytest
- Git and GitHub

## 2. Core Features

- Customer registration
- Recipient registration and retrieval
- Customer-specific recipient management
- Money transfer creation
- Automatic transfer fee calculation
- Transfer retrieval
- Customer transfer history
- Transfer cancellation
- Input validation and error handling
- Database constraints and relationships

## 3. Transfer Fee Calculation

The application calculates a transfer fee of 3% of the transfer amount, subject to a minimum fee of USD 2.00.

Examples:

| Transfer Amount | Fee |
|---:|---:|
| $10.00 | $2.00 |
| $50.00 | $2.00 |
| $100.00 | $3.00 |
| $1,000.00 | $30.00 |

Python's Decimal type is used for monetary calculations to improve accuracy and avoid floating-point precision issues.

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/customers` | Retrieve customers |
| POST | `/customers` | Register a customer |
| GET | `/customers/{customer_id}/recipients` | Retrieve customer recipients |
| POST | `/customers/{customer_id}/recipients` | Register a recipient |
| GET | `/health` | Health check |
| POST | `/transfers` | Create a transfer |
| GET | `/transfers/{transfer_id}` | Retrieve a transfer |
| PATCH | `/transfers/{transfer_id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{customer_id}/transfers` | Retrieve customer transfers |

Interactive API documentation is available at:

`http://localhost:8000/docs`

## 5. Database Design

The application uses PostgreSQL with three main tables:

- **Customers:** Stores customer information.
- **Recipients:** Stores recipient details and links each recipient to a customer.
- **Transfers:** Stores transfer amounts, fees, totals, statuses and timestamps.

Foreign keys, unique constraints and check constraints help maintain data integrity.

## 6. Development Focus and Priorities

For this project, I placed greater emphasis on backend development using **FastAPI and PostgreSQL**, because I believe the reliability of a money transfer platform depends primarily on how well its core business logic, data handling and transaction processes are implemented.

My main focus was to build a functional API that could manage the essential transfer operations, including customer registration, recipient management, transfer creation, fee calculation, transfer history and cancellation.

I prioritised:

- **API development:** Building RESTful endpoints with FastAPI to handle the core application functionality.
- **Business logic:** Implementing transfer fee calculations, amount validation and transfer status management.
- **Data integrity:** Designing relational database relationships and enforcing constraints to ensure that transfers are associated with the correct customers and recipients.
- **Error handling:** Handling invalid requests, duplicate records, missing customers and unsuccessful transfer operations.
- **Automated testing:** Testing the backend endpoints and business rules to verify that the application behaves as expected.
- **Containerisation:** Using Docker and Docker Compose to simplify backend and database setup.

I also developed a React frontend to provide a simple interface for interacting with the API and demonstrating the main transfer workflow. However, I intentionally allocated more development time to the backend rather than extensive frontend styling or additional interface features.

I made this decision because I wanted to establish a reliable backend foundation first, with clear business rules and testable functionality.

Given the available development time, I left more advanced features such as payment gateway integration, authentication, real-time exchange rates and fraud detection outside the current scope. These are areas I would consider in future iterations.

## 7. Running the Project

### Prerequisites

- Python
- Node.js and npm
- Docker Desktop
- Git

### Backend Setup

Clone the repository:

```bash
git clone https://github.com/beltasia/wiremit-money-transfer-api.git
cd "wiremit transfer service"
```

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your database connection using the environment variables described in `.env.example`.

### Start with Docker

Configure your private Docker environment file and start the services:

```bash
docker compose --env-file .env.docker up -d --build
```

The API will be available at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

## 8. Automated Testing

The backend automated tests use Pytest.

Run the test suite from the project root:

```bash
pytest -v
```

The current test suite completes with **8 passing tests**.

## 9. Security and Configuration

- Database credentials are supplied through environment variables.
- Environment files containing secrets are excluded from Git.
- Docker is used to provide a reproducible backend environment.
- Input validation is handled using Pydantic.
- Database constraints provide additional data integrity protection.

## 10. Future Improvements

Potential future improvements include:

- User authentication and role-based authorisation.
- Payment gateway integration.
- Real-time exchange rate integration.
- Transaction notifications.
- Enhanced fraud detection and transaction monitoring.
- Expanded automated test coverage.
- Continuous integration and deployment.

## 11. Project Status

This project is a functional prototype developed to demonstrate backend API development, database design, business logic implementation, automated testing and frontend integration.

It is not intended to represent a production-ready financial transfer platform.