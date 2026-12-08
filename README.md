# Rice Farm Yield Records and Season Analytics

A Python-based web application for managing rice farm records, farming seasons, input costs, yield computation, and season analytics.

---

## 1. Project Information

- **Project Title:** Rice Farm Yield Records and Season Analytics
- **Case Study:** CS-02
- **Course:** ELEC 4 â€“ Python Programming
- **Programming Language:** Python
- **Framework:** Flask
- **Database:** SQLite
- **Data Processing:** pandas
- **Data Visualization:** Matplotlib
- **Testing Framework:** pytest and unittest compatibility adapter
- **Project Status:** Local Development

**Live Application URL:** Not yet deployed.

---

## 2. Problem Statement, Objectives, and Intended Users

### Problem Statement

Managing rice farm information, farming seasons, input expenses, and harvested production manually can make record organization and production analysis difficult.

This project provides a centralized web-based system for recording and analyzing rice farming information.

### Objectives

- Digitize rice farm and season records.
- Manage farm information and agricultural production records.
- Record seed, fertilizer, and labor expenses.
- Calculate rice yield per hectare.
- Compare production across farming seasons.
- Export records into CSV format.
- Organize data processing through a structured pipeline.
- Provide REST API endpoints for system data.

### Intended Users

- Rice farm owners
- Agricultural record keepers
- Farm personnel
- Students and researchers studying agricultural data

---

## 3. Implemented Features

### Farm Records

Add, view, and manage farm information, including farm name, owner, location, and farm area.

### Season Records

Record season type, crop year, planting date, harvest date, harvested quantity, and associated farm.

### Input Cost Records

Track agricultural expenses under the following categories:

- Seed
- Fertilizer
- Labor

### Yield per Hectare

Automatically calculate rice yield using harvested kilograms divided by farm area in hectares.

### Season Comparison Analytics

Present rice production and yield comparisons through charts.

### CSV Export

Export farm and season records into CSV format.

### Record Protection

Prevent deletion of a season while it still has associated input cost records.

### REST API

Provide API routes for accessing and managing farm, season, input cost, yield, and analytics information.

### Data Processing Pipeline

Process rice farm records through six stages:

1. Acquire
2. Validate
3. Clean
4. Process
5. Store
6. Serve / Visualize

### Pipeline CSV Export

Save and download processed yield records through `pipeline_yield_results.csv`.

**Screenshots:** Add screenshots of the dashboard and major features here before final submission.

---

## 4. Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Runtime | Python 3.14.7 (development environment) |
| Web Framework | Flask |
| Database | SQLite |
| Data Processing | pandas |
| Data Visualization | Matplotlib |
| Frontend | HTML and CSS |
| Automated Testing | pytest |
| Compatibility Testing | unittest |
| Development Environment | Visual Studio Code |
| Version Control | Git (repository setup pending) |
| Hosting | Not yet deployed |

### Python Dependencies

The project dependencies are listed in:

`requirements.txt`

Install them using:

```powershell
python -m pip install -r requirements.txt
```

Verify installed packages:

```powershell
python -m pip list
```

Check dependency compatibility:

```powershell
python -m pip check
```

---

## 5. System Architecture

The application follows a modular structure.

### Main Components

- **Frontend:** HTML templates and CSS.
- **Application:** Flask routes and application logic.
- **API:** REST API endpoints.
- **Models:** Farm, Season, and InputCost classes.
- **Services:** Business logic and data operations.
- **Database:** SQLite database.
- **Pipeline:** Data validation, cleaning, processing, and export.
- **Tests:** Automated application and API tests.

### Architecture Diagram

A complete system architecture diagram is still pending implementation.

---

## 6. Data Processing Pipeline

The system implements a six-stage data processing pipeline.

| Stage | Description | Input | Output |
|---|---|---|---|
| Acquire | Retrieve farm and season records from the database. | SQLite records | Retrieved records |
| Validate | Check required fields and record values. | Retrieved records | Validated records |
| Clean | Clean text data and remove duplicate records. | Validated records | Clean records |
| Process | Calculate rice yield per hectare. | Clean records | Processed yield records |
| Store | Save processed records into a CSV file. | Processed records | CSV output |
| Serve / Visualize | Present processed yield information through the web application. | Processed records | Pipeline page and table |

### Pipeline Implementation

Main processor:

`pipeline/processor.py`

Pipeline documentation:

`docs/pipeline.md`

Pipeline interface:

`templates/pipeline.html`

Generated CSV:

`exports/pipeline_yield_results.csv`

### Pipeline Execution

The pipeline can be accessed through the application's Data Processing Pipeline page.

The CSV output can also be downloaded through the pipeline export feature.

**Mermaid pipeline diagram:** To be added and synchronized with `docs/pipeline.md` and the system pipeline page.

---

## 7. Python Course Topics Mapping

The project applies the following Python programming concepts:

| Python Topic | Project Application | File / Location |
|---|---|---|
| Variables | Store farm, season, and cost information | `models/` |
| Data Types | Strings, integers, floats, and Boolean values | `models/` |
| Lists | Store valid categories and sample records | `models/`, `scripts/seed.py` |
| Dictionaries | Convert model objects into dictionaries | `models/` |
| Conditional Statements | Validate input and process records | `models/`, `services/` |
| Loops | Process records and pipeline stages | `pipeline/processor.py` |
| Functions | Organize application and service operations | `services/`, `api/` |
| Modules | Separate application components | Project directories |
| File I/O | Generate and export CSV files | `pipeline/`, `app.py` |
| Object-Oriented Programming | Farm, Season, and InputCost classes | `models/` |
| Exception Handling | Handle validation and application errors | Application modules |

---

## 8. RESTful API

The application provides REST API endpoints through Flask Blueprint.

**Base URL (local development):**

`http://127.0.0.1:5001/api`

**Implementation:** `api/routes.py`

**Business Logic:** `services/`

### API Endpoints

| Method | Endpoint | Description | Request Body | Success Status |
|---|---|---|---|---:|
| GET | `/api/` | Display API information and available endpoints | None | 200 |
| GET | `/api/farms` | Retrieve all farm records | None | 200 |
| GET | `/api/farms/{farm_id}` | Retrieve a specific farm | None | 200 |
| POST | `/api/farms` | Create a new farm | Farm JSON | 201 |
| PUT | `/api/farms/{farm_id}` | Update an existing farm | Farm JSON | 200 |
| DELETE | `/api/farms/{farm_id}` | Delete a farm | None | 200 |
| GET | `/api/seasons` | Retrieve all season records | None | 200 |
| GET | `/api/seasons/{season_id}` | Retrieve a specific season | None | 200 |
| POST | `/api/seasons` | Create a new season | Season JSON | 201 |
| PUT | `/api/seasons/{season_id}` | Update an existing season | Season JSON | 200 |
| DELETE | `/api/seasons/{season_id}` | Delete a season | None | 200 |
| GET | `/api/input-costs` | Retrieve all input cost records | None | 200 |
| POST | `/api/input-costs` | Create a new input cost | Input Cost JSON | 201 |
| PUT | `/api/input-costs/{cost_id}` | Update an existing input cost | Input Cost JSON | 200 |
| DELETE | `/api/input-costs/{cost_id}` | Delete an input cost | None | 200 |
| GET | `/api/seasons/{season_id}/input-costs` | Retrieve costs for a specific season | None | 200 |
| GET | `/api/yield` | Retrieve calculated yield records | None | 200 |
| GET | `/api/analytics` | Retrieve season analytics and average yield | None | 200 |
| GET | `/api/weather/season/{season_id}` | Retrieve historical weather data for a farming season | None | 200 / 404 / 503 |
### 1. Create a Farm

**Endpoint:** `POST /api/farms`

Required JSON fields:

- `farm_name`
- `owner_name`
- `location`
- `area_hectares`

Example request:

```json
{
  "farm_name": "Sample Rice Farm",
  "owner_name": "Juan Dela Cruz",
  "location": "Lingayen, Pangasinan",
  "area_hectares": 2.5
}
```

Example response:

```json
{
  "success": true,
  "message": "Farm created successfully.",
  "data": {
    "id": 21,
    "farm_name": "Sample Rice Farm",
    "owner_name": "Juan Dela Cruz",
    "location": "Lingayen, Pangasinan",
    "area_hectares": 2.5
  }
}
```

### 2. Create a Season

**Endpoint:** `POST /api/seasons`

Required JSON fields:

- `farm_id`
- `season_type`
- `crop_year`
- `planting_date`
- `harvest_date`

Optional JSON fields:

- `harvested_kg`
- `notes`

Example request:

```json
{
  "farm_id": 1,
  "season_type": "Wet Season",
  "crop_year": 2026,
  "planting_date": "2026-06-01",
  "harvest_date": "2026-10-15",
  "harvested_kg": 10000,
  "notes": "Sample harvest record"
}
```

Example response structure:

```json
{
  "success": true,
  "message": "Season created successfully.",
  "data": {
    "id": 21,
    "farm_id": 1,
    "season_type": "Wet Season",
    "crop_year": 2026,
    "planting_date": "2026-06-01",
    "harvest_date": "2026-10-15",
    "harvested_kg": 10000,
    "notes": "Sample harvest record"
  }
}
```

### 3. Create an Input Cost

**Endpoint:** `POST /api/input-costs`

Required JSON fields:

- `season_id`
- `category`
- `amount`

Optional JSON field:

- `description`

Allowed categories:

- Seed
- Fertilizer
- Labor

Example request:

```json
{
  "season_id": 1,
  "category": "Fertilizer",
  "amount": 2500,
  "description": "Rice fertilizer expenses"
}
```

Example response structure:

```json
{
  "success": true,
  "message": "Input cost created successfully.",
  "data": {
    "id": 21,
    "season_id": 1,
    "category": "Fertilizer",
    "amount": 2500,
    "description": "Rice fertilizer expenses"
  }
}
```

### 4. Retrieve Yield Records

**Endpoint:** `GET /api/yield`

Example response structure:

```json
{
  "success": true,
  "data": [
    {
      "season_id": 1,
      "farm_name": "Sample Rice Farm",
      "owner_name": "Juan Dela Cruz",
      "area_hectares": 2.5,
      "season_type": "Wet Season",
      "crop_year": 2026,
      "harvested_kg": 10000,
      "yield_per_hectare": 4000.0
    }
  ]
}
```

### 5. Retrieve Season Analytics

**Endpoint:** `GET /api/analytics`

Example response structure:

```json
{
  "success": true,
  "data": [],
  "average_yield": [
    {
      "season_type": "Wet Season",
      "yield_per_hectare": 4000.0
    }
  ]
}
```

The values above are illustrative response examples. Actual records depend on the current database contents.

### HTTP Status Codes and Error Handling

| Status Code | Meaning | Example |
|---|---|---|
| 200 | Request successful | Retrieve records |
| 201 | Resource created | Create farm, season, or input cost |
| 400 | Invalid request or validation error | Missing required fields or invalid JSON |
| 404 | Requested record not found | Farm or season does not exist |

Example error response:

```json
{
  "success": false,
  "message": "Farm not found."
}
```

### Authentication and Access

The current API does not implement login authentication, authorization, or role-based access control. The endpoints are available without user authentication in the local development version.

### API Testing

API tests are located in:

`tests/test_api.py`

Run the API and application tests:

```powershell
python -m pytest tests/test_api.py tests/test_app.py -v
```

## 9. External API Integration

The project integrates the **Open-Meteo Historical Weather API** to retrieve historical weather information for a registered rice farming season.

**Implementation:** `services/weather_service.py`

**API Route:** `GET /api/weather/season/{season_id}`

The weather service uses the farm location and the season's planting and harvest dates to retrieve available historical weather data.

**Weather information includes:**
- Geographic location and country
- Latitude and longitude
- Number of recorded days
- Average temperature
- Total precipitation
- Daily weather values

**Reliability and error handling:**
- HTTP request timeout is configured.
- Invalid dates and unavailable locations are handled.
- Recent dates outside the historical data availability window are rejected.
- Friendly service errors are returned by the API.
- Successful weather results are cached for one hour.
- External API requests are mocked during automated tests.

**Service tests:** `tests/test_weather_service.py`

**Source:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)

The main farm, season, input cost, and yield records continue to use the local SQLite database.

---

## 10. Installation and Running the Application

### Requirements

- Python 3.11 or newer
- Visual Studio Code or another Python editor
- Windows PowerShell or a compatible terminal

### Step 1: Open the Project

Open the project folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Initialize the Database

```powershell
python -m database.db
```

### Step 6: Generate Sample Data

```powershell
python -m scripts.seed
```

The seeding script adds sample records without intentionally duplicating existing sample farm names or replacing existing records.

The currently verified local database contains:

| Table | Records |
|---|---:|
| Farms | 20 |
| Seasons | 20 |
| Input Costs | 20 |

### Step 7: Run the Application

```powershell
python app.py
```

Open the application in a browser:

`http://127.0.0.1:5001`

---

## 11. Environment Variables

The application configuration is defined in:

`config.py`

| Variable | Purpose | Current Configuration |
|---|---|---|
| `SECRET_KEY` | Flask application secret key | Environment variable with development fallback |
| `DATABASE` | SQLite database path | `database/rice_farm.db` |
| `EXPORT_FOLDER` | CSV export directory | `exports/` |
| `TESTING` | Application testing configuration | `False` |

A production environment configuration and `.env.example` file remain to be completed.

The development secret key must be replaced with a secure environment variable before deployment.

---

## 12. Database Setup and Sample Data

The project uses SQLite.

Database file:

`database/rice_farm.db`

### Database Tables

#### Farms

Stores farm information.

- id
- farm_name
- owner_name
- location
- area_hectares
- created_at

#### Seasons

Stores rice farming season information.

- id
- farm_id
- season_type
- crop_year
- planting_date
- harvest_date
- harvested_kg
- notes
- created_at

#### Input Costs

Stores agricultural expenses.

- id
- season_id
- category
- amount
- description

### Database Relationships

- One farm can have multiple seasons.
- One season belongs to a farm.
- One season can have multiple input cost records.
- Each input cost belongs to a season.

### Sample Data Command

```powershell
python -m scripts.seed
```

### Database Verification

```powershell
python -m pytest -v
```

The local development database has been verified to contain at least 20 records in each main table.

A database ERD and complete seed-data documentation remain to be added.

---

## 13. Testing and Quality Assurance

The project uses pytest for application and API testing, together with Python's built-in unittest framework for model, pipeline, API, and external weather service tests.

### Run the Pytest Suite

```powershell
python -m pytest -v
```

### Run the Required Unittest Discovery Command

```powershell
python -m unittest discover -s tests -v 2> docs/test-results.txt
```

The unittest discovery command executes the model, pipeline, API, and weather service unit tests. It also runs the pytest compatibility adapter for the application and API test files.

### Test Coverage

The automated tests cover:

- API home and data endpoints
- Farm record retrieval and creation
- Season record retrieval and creation
- Input cost records
- Yield information
- Analytics page
- CSV export
- Season deletion protection
- Pipeline page
- Pipeline CSV export
- Historical weather API integration
- Weather service error handling and caching

### Latest Verified Test Results

| Test Execution | Result |
|---|---|
| Complete pytest suite (`python -m pytest tests -v`) | 89 passed |
| Model unit tests | 22 passed |
| Pipeline unit tests | 10 passed |
| API unit tests | 28 passed |
| Weather service unit tests | 7 passed |
| Combined model, pipeline, API, and weather service unittest suites | 67 passed |
| Unittest discovery (`python -m unittest discover -s tests -v`) | 68 tests passed |
| Failed tests | 0 |

The unittest discovery report is saved in `docs/test-results.txt`.

The test suite includes positive, negative, and boundary test cases, validation checks, API endpoint tests, and pipeline-stage tests.
---

## 14. Deployment

The application currently runs locally using Flask.

Local development URL:

`http://127.0.0.1:5001`

Online deployment has not yet been completed.

Deployment requirements include:

- Select a supported hosting platform.
- Configure production environment variables.
- Use a production WSGI server.
- Configure persistent database storage.
- Test the application after deployment.
- Document the live application URL and hosting limitations.

---

## 15. AI Slop vs. Engineered UI/UX Comparison

The project UI is being developed and reviewed to improve usability, code organization, validation, and responsiveness.

The required comparison between an initial unreviewed AI-generated version and the engineered version has not yet been completed.

The comparison must include:

| Evaluation Area | Initial Version | Engineered Version |
|---|---|---|
| Code Structure | Pending | Pending |
| Readability | Pending | Pending |
| Validation | Pending | Pending |
| Error Handling | Pending | Pending |
| Security | Pending | Pending |
| Accessibility | Pending | Pending |
| Responsiveness | Pending | Pending |
| Performance | Pending | Pending |
| Tests | Pending | Pending |
| Documentation | Pending | Pending |

Required desktop and mobile screenshots, test results, and comparison documentation remain to be added.

---

## 16. AI Usage Disclosure

AI assistance may be used during development for:

- Understanding programming concepts.
- Debugging and troubleshooting.
- Reviewing code structure.
- Improving documentation.
- Suggesting test cases.
- Improving user interface design.

All generated or suggested code must be reviewed, tested, and understood by the project developer.

The final AI usage disclosure should describe the actual tools and assistance used during the project.

---

## 17. Contributors

| Member Name | GitHub Username | Role |
|---|---|---|
| To be completed | To be completed | To be completed |

GitHub repository setup and contributor documentation have not yet been completed.

---

## Project Status

The Rice Farm Yield Records and Season Analytics system currently includes:

- Farm record management
- Season record management
- Input cost tracking
- Yield computation
- Season comparison analytics
- CSV export
- REST API
- Six-stage data processing pipeline
- Sample-data seeding script
- Automated application and API tests

### Verified Local Results

- 20 farm records
- 20 season records
- 20 input cost records
- Zero orphan season records
- Zero orphan input cost records
- Zero foreign key errors
- 20 application and API tests passing
- 21 total tests passing when the compatibility adapter is included

Further development and verification will follow the ELEC 4 Python Case Study Project requirements.

