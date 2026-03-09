Demo (example) — running the renamed demo test

This is the example README created by the assistant. It references the renamed example test files.

Run the included demo test (uses jsonplaceholder.typicode.com):

```bash
pytest httpfpt/testcases/test_project/test_demo_api_example.py -q
```

Notes:
- The example test uses `FakeRedis` to avoid requiring a real Redis server. When you switch to real Redis, remove the test's monkeypatch and run `python httpfpt/run.py` to populate Redis.
