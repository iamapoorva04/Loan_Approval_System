# Loan Approval / Eligibility Estimator

A Django web application that estimates eligibility for several types of loans using indicative Indian lending criteria and, for supported loan types, a trained machine-learning approval model.

> [!IMPORTANT]
> This project is for educational and informational use only. It does not provide financial advice or a real lender's eligibility decision. Rates, limits, credit criteria, and lending policies vary by institution and may change.

## Features

- Loan eligibility checker for:
  - Home loans
  - Personal loans
  - Vehicle loans
  - Gold loans
  - Education loans
  - Business / MSME loans
- Rule-based checks for CIBIL score, income, age, tenure, FOIR, loan-to-value, collateral, and other loan-specific criteria
- Estimated EMI or monthly interest at a loan-category-specific indicative rate
- Optional ML probability indicator for home, personal, and vehicle loans
- Clear pass/fail details and practical tips for criteria that are not met
- Responsive Django interface

## How It Works

1. The user chooses a loan type.
2. Django validates the submitted application details.
3. The applicable rule engine calculates basic eligibility checks and estimated repayment costs.
4. For home, personal, and vehicle loans, optional asset details activate the ML indicator.
5. The result page shows each check, the overall verdict, and an estimated approval probability where available.

The ML model does not override the rule-based verdict. It is shown as an additional indicator when all required asset fields are supplied.

### Model Details

The saved model and metadata are stored in `ml/artifacts/`.

- Test accuracy: `98.36%`
- Test ROC-AUC: `0.9989`
- Framework: scikit-learn
- Serialization: Joblib
- Input features include income, loan amount, tenure, CIBIL score, assets, dependents, education, and employment type
- Values outside the model's training ranges are flagged in the result

## Tech Stack

- Python 3.12
- Django
- scikit-learn
- pandas
- NumPy
- Joblib
- SQLite
- HTML, CSS, and JavaScript

## Project Structure

```text
loan-scam/
├── config/                 # Django project settings and URLs
├── eligibility/            # Loan eligibility application
│   ├── templates/          # Picker and results templates
│   ├── static/             # CSS and JavaScript
│   ├── assessment.py       # Combines rule checks and ML prediction
│   ├── rules.py            # Loan-specific eligibility rules
│   ├── forms.py            # Dynamic application forms
│   └── services.py         # Model loading and prediction
├── ml/
│   ├── artifacts/          # Trained model and metadata
│   ├── data/               # Training dataset
│   └── notebooks/          # Exploratory training notebook
├── manage.py
└── db.sqlite3
```

## Local Setup

### Windows

Use the existing virtual environment if it is correctly configured:

```powershell
.\venv\Scripts\activate
python manage.py migrate
python manage.py runserver
```

If the bundled `venv` was copied from another computer, it may contain an invalid interpreter path. Create a fresh environment instead:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install django pandas numpy scikit-learn joblib
python manage.py migrate
python manage.py runserver
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install django pandas numpy scikit-learn joblib
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in a browser.

## Running with a Custom Address

```powershell
python manage.py runserver 127.0.0.1:8000
```

To expose the development server to the local network:

```powershell
python manage.py runserver 0.0.0.0:8000
```

For Django to accept an alternate hostname, add it to `ALLOWED_HOSTS` in `config/settings.py`.

## Useful Django Commands

```powershell
python manage.py check
python manage.py migrate
python manage.py test
python manage.py makemigrations
python manage.py createsuperuser
```

## Routes

| Route | Description |
| --- | --- |
| `/` | Loan type picker |
| `/check/home/` | Home loan eligibility |
| `/check/personal/` | Personal loan eligibility |
| `/check/vehicle/` | Vehicle loan eligibility |
| `/check/gold/` | Gold loan eligibility |
| `/check/education/` | Education loan eligibility |
| `/check/business/` | Business / MSME loan eligibility |
| `/admin/` | Django administration |

## Data and Security Notes

- The application currently uses SQLite.
- Application submissions are processed in the form and are not configured to persist as customer records.
- Keep `SECRET_KEY` private and set `DEBUG = False` before deploying.
- Configure a production database, allowed hosts, HTTPS, static-file serving, and secret management before use outside local development.

## License

No license has been specified for this project. All rights remain with the repository owner unless a license is added.
