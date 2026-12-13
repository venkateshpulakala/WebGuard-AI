# WebGuard AI

**WebGuard AI** is a website vulnerability detection and security
assessment project. It scans a user-provided website, checks common
web-security weaknesses, analyzes the collected results, and presents
scan information through a web interface and JSON reports.

> **Project status:** Core rule-based scanning, backend API,
> MySQL-backed scan history, and the frontend dashboard have been
> developed. AI/ML components have been explored experimentally; their
> complete integration into the live scanning workflow and reliable
> evaluation are still work in progress.

------------------------------------------------------------------------

## Table of Contents

-   [Features](#features)
-   [How It Works](#how-it-works)
-   [Technology Stack](#technology-stack)
-   [Dataset](#dataset)
-   [Project Structure](#project-structure)
-   [Installation](#installation)
-   [Configuration](#configuration)
-   [Run the Project](#run-the-project)
-   [API Endpoints](#api-endpoints)
-   [Scan Output](#scan-output)
-   [AI and Machine Learning Status](#ai-and-machine-learning-status)
-   [Limitations](#limitations)
-   [Responsible Use](#responsible-use)
-   [Future Improvements](#future-improvements)

------------------------------------------------------------------------

## Features

### Website scanning

The scanner includes modules for checking:

-   Security headers, including CSP, HSTS, and `X-Content-Type-Options`
-   SSL/TLS certificate and HTTPS configuration
-   Cookie security attributes such as `Secure`, `HttpOnly`, and
    `SameSite`
-   Clickjacking protection
-   CORS configuration
-   Sensitive file and backup-file exposure
-   Directory listing exposure
-   DNS records
-   Website crawling and page discovery
-   Endpoint and form discovery
-   HTML-related security indicators
-   Information disclosure, such as server details and exposed paths
-   Website technology detection

### Finding analysis

The analysis layer includes:

-   Centralized severity assessment
-   Finding validation
-   False-positive filtering
-   Risk analysis and prioritization
-   CVE-related analysis/correlation (currently partial; see
    limitations) 

### Backend and dashboard

-   FastAPI backend
-   Scan execution and result retrieval through API routes
-   MySQL database for persistent scan history and scan information
-   JSON scan report generation
-   Frontend dashboard with navigation and scan-related views

------------------------------------------------------------------------

## How It Works

1.  A user submits a target website URL.
2.  The backend validates the URL.
3.  The scanner collects website information, pages, endpoints, HTTP
    responses, headers, cookies, DNS data, and detected technologies.
4.  Individual security modules inspect the collected information.
5.  The analysis layer validates findings, filters possible false
    positives, assigns severity, and assesses risk.
6.  Scan information is stored in MySQL and a JSON report is generated.
7.  The frontend retrieves and displays scan information.

The scanner uses **rule-based checks** for its core security findings. A
detected issue should be treated as a finding that may require manual
verification, not as proof that a website is exploitable.

------------------------------------------------------------------------

## Technology Stack

  Area                        Technologies
  --------------------------- --------------------------------------------
  Backend/API                 Python, FastAPI
  Frontend                    HTML, CSS, JavaScript
  Database                    MySQL
  HTTP communication          Python HTTP client libraries
  HTML parsing and crawling   BeautifulSoup, Python collections
  DNS checks                  `dnspython`
  Reports                     JSON
  AI/ML experimentation       PyTorch and supporting model/scaling files
  Development                 Python virtual environment, Git

The exact installed Python package versions should be taken from the
project's `requirements.txt`.

------------------------------------------------------------------------

## Dataset

**The current rule-based website scanner does not depend on a fixed
external dataset.** It analyzes the live website URL supplied by the
user and collects its responses, pages, headers, endpoints, DNS
information, and other observable properties.

### AI/ML experimental data

The project also contains experimental AI/ML model artifacts, including:

-   `app/ai/models/vae_predictor.py`
-   `vae_model.pth`
-   `vae_scaler.pkl`
-   `test_vae_predictor.py`

The VAE experiment was tested with only a very small number of scan
reports (two training reports were noted during development). This is
**not a sufficiently large or representative dataset** for claiming
reliable model performance.

No verified public vulnerability dataset, labelled dataset name,
download URL, dataset version, or train/test benchmark has been
established in the project information reviewed so far. Therefore, this
README does not claim that the system was trained on a recognised
external dataset.

For a proper ML evaluation, prepare a documented dataset containing
labelled scan findings or website/security examples. Record its source,
licence, collection method, labels, preprocessing, train/validation/test
split, and evaluation metrics before reporting model performance.

------------------------------------------------------------------------

## Project Structure

The project has been developed in phases, and the folder layout has
evolved. The following is a **logical overview of the main components**,
not a guarantee that every optional file is present under exactly this
path in every checkout.

``` text
WebGuard AI/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── scan_routes.py
│   │   │   ├── result_routes.py
│   │   │   ├── history_routes.py
│   │   │   └── report_routes.py
│   │   │
│   │   ├── services/
│   │   │   ├── scan_service.py
│   │   │   └── report_service.py
│   │   │
│   │   ├── database/
│   │   │   ├── database.py
│   │   │   └── models.py
│   │   │
│   │   ├── schemas/
│   │   ├── scanner/
│   │   │   ├── scanner_engine.py
│   │   │   ├── security_headers.py
│   │   │   ├── ssl_analyzer.py
│   │   │   ├── cookie_analyzer.py
│   │   │   ├── clickjacking.py
│   │   │   ├── cors_analyzer.py
│   │   │   ├── website_crawler.py
│   │   │   ├── directory_listing.py
│   │   │   ├── dns_analyzer.py
│   │   │   ├── endpoint_discovery.py
│   │   │   ├── html_analysis.py
│   │   │   ├── information_disclosure.py
│   │   │   ├── sensitive_files.py
│   │   │   └── technology_detection.py
│   │   │
│   │   ├── analyzer/
│   │   │   ├── severity_analyzer.py
│   │   │   ├── validator.py
│   │   │   ├── false_positive_filter.py
│   │   │   ├── risk_analyzer.py
│   │   │   └── cve_analyzer.py
│   │   │
│   │   ├── ai/
│   │   │   └── models/
│   │   │
│   │   └── reports/
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── script.js
│       └── dashboard.js
│
├── .gitignore
└── README.md
```

Some names and locations above describe the project's component
organisation. Check the actual repository before relying on this as an
exact file manifest.

------------------------------------------------------------------------

## Installation

### 1. Clone the repository

``` bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd "WebGuard AI"
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `requirements.txt` is not populated yet, install the project's actual
dependencies and generate it from the activated environment:

``` bash
python -m pip freeze > requirements.txt
```

Review the generated file before committing it. A full `pip freeze`
records every installed package in that environment, including packages
that may not be directly required by the project.

------------------------------------------------------------------------

## Configuration

Create a local `.env` file in the backend directory and configure the
database connection and any external API credentials required by the
code.

Example template (adjust variable names to match the application's
settings):

``` env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=webguard_ai
```

-   Create the MySQL database before starting the application, unless
    the application creates it automatically.
-   Never commit `.env`, database passwords, API keys, or other secrets.
-   Keep `.env.example` limited to placeholder values.
-   Confirm the exact environment-variable names by checking the backend
    configuration code.

------------------------------------------------------------------------

## Run the Project

### Start the backend

From the `backend` directory, activate the virtual environment and run:

``` bash
uvicorn app.main:app --reload
```

The API is normally available at:

``` text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

``` text
http://127.0.0.1:8000/docs
```

### Start the frontend

Open the frontend through a local development server (for example, the
VS Code Live Server extension). Do not open the HTML file in a way that
causes its JavaScript or API requests to resolve to incorrect paths.

Make sure the frontend API base URL points to the running backend.

------------------------------------------------------------------------

## API Endpoints

The backend has been developed around scan submission and
scan-result/history retrieval. The route set discussed during
development includes:

  Method   Endpoint          Purpose
  -------- ----------------- ------------------------------------
  `POST`   `/scan`           Submit a website for scanning
  `GET`    `/scan/{id}`      Retrieve scan status/details
  `GET`    `/results/{id}`   Retrieve scan results
  `GET`    `/history`        Retrieve scan history
  `GET`    `/report/{id}`    Retrieve or download a scan report

Check the running `/docs` page for the exact registered paths, request
schemas, and response formats in the current version.

------------------------------------------------------------------------

## Scan Output

The scanner generates JSON reports. The report structure developed for
the project can include:

-   `vulnerabilities`
-   `endpoints`
-   `discovered_pages`
-   `technologies`
-   `http_information`
-   `scanner_results`
-   `cve_findings`

Reports have been saved under the backend application's reports
directory, for example:

``` text
backend/app/reports/
```

The exact report path is determined by the current report-generator
configuration. Generated reports may contain information about the
target website; review them before sharing publicly.

------------------------------------------------------------------------

## AI and Machine Learning Status

AI/ML work has been explored alongside the rule-based scanner.
Model-related files include a VAE predictor and saved model/scaler
artifacts. RGCN and Transformer-based approaches have also been part of
the planned/experimental project direction.

Important status distinction:

-   The rule-based scanner is the established detection path.
-   Experimental model files do not by themselves prove that AI
    predictions are being invoked during every scan.
-   Scanner-to-model integration and end-to-end verification remain
    necessary.
-   The very small VAE experiment is not enough to support accuracy or
    generalisation claims.
-   Do not describe the project as a fully AI-powered vulnerability
    detector until the integrated workflow is verified and evaluated on
    a suitable labelled dataset.

------------------------------------------------------------------------

## Limitations

-   Findings depend on what the target website exposes to the scanner.
-   Some responses (such as redirects, access-denied responses, rate
    limits, or bot protection) can make a check inconclusive.
-   A status code alone does not prove that a sensitive file or
    vulnerability is exposed.
-   CVE matching/correlation is partial and should not be treated as
    confirmed exploitability.
-   The ML experiment needs a larger, documented dataset and proper
    evaluation.
-   Scanning authenticated pages or complex application workflows may
    require additional support.

------------------------------------------------------------------------

## Responsible Use

Use WebGuard AI only on websites that you own or have explicit
permission to assess. Do not use it to disrupt services, bypass access
controls, access private data, or perform unauthorised testing. Follow
applicable laws, website terms, and responsible disclosure practices.

------------------------------------------------------------------------

## Future Improvements

-   Complete and verify AI/ML integration with the scanner pipeline.
-   Build a properly labelled and documented vulnerability dataset.
-   Evaluate models using suitable metrics and held-out test data.
-   Improve CVE correlation and finding verification.
-   Add automated tests and integration tests for scanner modules and
    API routes.
-   Improve scan progress, error handling, and report presentation.
-   Add authentication and role-based access if the application is
    deployed for multiple users.
-   Add deployment and operational documentation.
