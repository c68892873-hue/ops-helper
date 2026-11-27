# ops-helper

Small health sweep I run before and after deploys: hits each endpoint in `targets.json`,
checks the status code, latency and how long the TLS certificate has left, and prints a table.
Exit code is non-zero if anything is down, so it drops straight into CI or a cron job.

```sh
pip install -e .
cp targets.example.json targets.json   # edit to taste
ops-helper                             # table
ops-helper -t prod --json              # only targets tagged prod, JSON output
```

No dependencies beyond the standard library; Python 3.10+.


## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests
```

## License

MIT
