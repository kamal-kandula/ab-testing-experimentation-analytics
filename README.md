# A/B Testing & Experimentation Analytics

A reproducible two-arm conversion experiment analyzer with input validation, conversion-rate lift, a two-proportion significance test, and a 95% confidence interval for absolute lift.

## Implemented

- Validate unique user assignments within each experiment arm and boolean conversion outcomes.
- Calculate control and treatment sample sizes, conversions, and conversion rates.
- Calculate absolute and relative lift.
- Run a two-sided pooled two-proportion z-test using the normal approximation.
- Report a 95% Wald confidence interval for the absolute difference in conversion rates.
- Expose the analysis through FastAPI and test the domain and HTTP contracts in CI.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

## Run the API

```bash
uvicorn ab_testing_experimentation_analytics.api:app --reload
```

Open http://127.0.0.1:8000/docs and submit POST /analyze with records such as:

```json
{
  "records": [
    {"user_id": "c-1", "variant": "control", "converted": false},
    {"user_id": "c-2", "variant": "control", "converted": true},
    {"user_id": "t-1", "variant": "treatment", "converted": true},
    {"user_id": "t-2", "variant": "treatment", "converted": true}
  ]
}
```

## Statistical interpretation

The z-test assumes independent observations and a valid randomized two-arm design. The confidence interval is an unpooled Wald interval and can perform poorly with small samples or rates near 0/1. This project does not yet check sample-ratio mismatch, repeated peeking, clustering, covariate adjustment, multiple comparisons, or experiment assignment integrity. A p-value is not the probability that the treatment works and does not establish causality when randomization assumptions fail.

## Scope

Example records are synthetic. No experiment result, customer dataset, or production deployment is claimed. Review sample sizes, experiment design, guardrail metrics, and practical effect size before making a product decision.

## License

MIT