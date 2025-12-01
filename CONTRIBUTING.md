---
project: OppVest
description: Cloud-hosted Software-as-a-Service. OppVest is a financial planning dashboard combining real estate, job, and stock market data in one place.
language: Python, HTML, CSS, JavaScript
environment: Python Virtual Environment, TailwindCSS Watcher, Flask Development Server
requires:
  - python3
  - pip3
  - node
  - npm
  - tailwindcss
startup:
  - nvim . --(open editor at project root)
  - python app.py --(start flask development server at configured port)
  - npm run dev:css --(start tailwindcss watcher)
  - source .venv/bin/venv --(start python virtual environment)
other:
  - python -m venv .venv --(initialize python virtual environment in project directory)
  - pip install -r requirements.txt --(install project dependencies)
  - pip freeze > requirements.txt --(echo all installed depndencies to requirements.txt)
  - deactivate --(deactivate python virtual environment)
  - https://localhost:5001/ --(URL for locally hosted flask app for development and testing)
---
> [!NOTE]
> The above YAML meta-data is used by the [Bocan Online Developer Toolkit](https://github.com/BocanOnline/PythonUtilities)

