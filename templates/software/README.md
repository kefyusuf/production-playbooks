# Software delivery playbook

Use this recipe to take one small, testable correction from a failing regression to a reviewed pull request. Release, rollout, production verification, and rollback are outside this recipe. Copy this folder, keep your own CI, and replace the synthetic example with a real behavior. Python is used only for the example.

## Quickstart

From this folder, run the example with Python 3.12:

```sh
python3 examples/basket-discount/verify.py
```

No dependencies, API keys, or services are required. Use `python` if that is your Python executable on Windows. The verifier copies each fixture into an isolated temporary directory, runs the same regression on both, then checks the rest of the fixed implementation. Its own exit code is zero only when the expected RED and the full GREEN are observed.

Three items cost 100 minor units each. A 100-unit discount must be split 34/33/33, with SKU order breaking equal remainders. The old calculation allocates 33/33/33 and charges 201; the fixed calculation allocates the full discount and charges 200. The example uses integer arithmetic; it is not a full pricing engine.

## Use it on a real change

1. Describe one observable failure and the expected result. Record the base SHA, how to run the test, and what is out of scope.
2. Add a single regression to a baseline revision. Run it before the fix. Confirm the failure is the business assertion, not a missing dependency, unrelated exception, or timeout.
3. Fix the behavior without changing the regression. Re-run it, then run the relevant suite. Record the exact revision for each result; re-run if the tested tree changes.
4. Fill in the [PR checklist](pull-request-template.md). Have a reviewer validate the scope and evidence before merging. Keep your existing CI and approval rules.

The example fixtures make the demonstration portable. In real work, keep RED/GREEN evidence tied to the exact commits or snapshots you tested.
