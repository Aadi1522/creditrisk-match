# CreditRisk Match

A Streamlit portfolio project that screens credit risk and matches applicants to lenders using configurable policies for doctors and chartered accountants.

## Features

- Applicant credit-risk screening with explanations
- Current and post-loan fixed-obligation-to-income ratio (FOIR) calculations
- Lender matching based on policy criteria
- Applicant review and saved matching results

## Project status

The rule-based screening and matching workflow is working. All 24 automated tests passed in the latest local run.

The project does not yet predict loan default. Lender policies have not been independently verified against current lender requirements.

## Data

Applicant records and the lender-policy workbook are excluded from this repository.

## Run locally

Install the dependencies:

```bash
pip install -r requirements.txt
```

Place the applicant datasets in `data/` and the lender-policy workbook in `lender_research/`. These files are not included in the repository, so the dashboard won’t run with the repository alone.

Start the dashboard:

```bash
streamlit run dashboard/app.py
```
