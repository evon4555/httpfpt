TESTCASE AUTHORING GUIDE — httpfpt framework
===========================================

Goal
----
Provide a concise, step-by-step guide so a new engineer can author YAML testcases, run them locally, and (optionally) use a real Redis server for framework features.

Files referenced in this guide
- `httpfpt/data/test_data/test_project/demo_api_example.yaml` (example YAML)
- `httpfpt/data/test_data/test_project/ticket_e2e_example.yaml` (E2E example YAML)
- `httpfpt/testcases/test_project/test_demo_api_example.py` (demo test)
- `core/conf.toml` (framework configuration)
- `httpfpt/conftest.py` (pytest hooks)

Files added by this guide (examples)
- `httpfpt/data/test_data/test_project/demo_api_example.yaml` — demo single-API example (created by assistant)
- `httpfpt/data/test_data/test_project/ticket_e2e_example.yaml` — E2E flow example (created by assistant)
- `httpfpt/testcases/test_project/test_demo_api_example.py` — runnable pytest that uses `FakeRedis` (created by assistant)
- `DEMO_README_example.md` — short demo README (created by assistant)

If you want to remove these example files later, delete the `_example` files and revert any tests to point to your canonical YAMLs.

Renamed / deprecated originals
- The original files created during the demo remain in the repo but are marked `DEPRECATED` at their top and point to the `_example` files.
- Deprecated originals:
  - `httpfpt/data/test_data/test_project/demo_api.yaml`
  - `httpfpt/data/test_data/test_project/ticket_e2e.yaml`
  - `httpfpt/testcases/test_project/test_demo_api.py`
  - `DEMO_README.md`

If you prefer a clean state, you can safely delete the deprecated files listed above.

Quickstart (happy path)
-----------------------
1. From workspace root run the demo test (no Redis required):

```bash
pytest httpfpt/testcases/test_project/test_demo_api_example.py -q
```

2. The demo uses `jsonplaceholder.typicode.com` and will pass if network access is available.

When to skip Redis
-------------------
- If you want to run a single-case or small demo, load the YAML directly and call `send_request.send_request(single_case)` (this is simplest).
- Use the demo test variant that reads the YAML and constructs a `single_case` dict (no Redis dependency).

Using the framework helpers with Redis
-------------------------------------
The framework provides helpers such as `case_data_init()` and `get_testcase_data()` which expect case-data to be cached in Redis.

To use those helpers (recommended for full framework behavior):
1. Start Redis (Docker example):

```bash
docker run -d --name redis -p 6379:6379 redis:7
```

2. Verify Redis connection from Python:

```python
from httpfpt.db.redis import redis_client
redis_client.ping()
```

3. Ensure configuration in `core/conf.toml` matches your Redis (defaults use 127.0.0.1:6379).

4. Run the framework `run()` entrypoint (it calls `case_data_init()` and populates Redis):

```bash
python httpfpt/run.py
```

5. Or run tests that use `get_testcase_data()` after Redis is running:

```bash
pytest tests_that_use_get_testcase_data -q
```

YAML test case structure (minimum fields)
------------------------------------------
- `config`:
  - `allure` → `epic`, `feature`, `story` (strings)
  - `request` → `env` (e.g., `dev.env`), optional request defaults (`timeout`, `verify`, `proxies`...)
  - `module` → a short module/tag name
- `test_steps`: either a dict (single step) or a list of steps; each step must include at least:
  - `name` (string)
  - `case_id` (string unique across project)
  - `request` with `method` and `url` (url may be path; `env` supplies HOST if path)

Minimal example (see `demo_api_example.yaml`):

```yaml
config:
  allure:
    epic: demo接口
    feature: demo模块
    story: 简单 GET 演示
  request:
    env: dev.env
  module: demo

test_steps:
  - name: 获取 post 1
    case_id: demo_get_001
    request:
      method: GET
      url: /posts/1
    teardown:
      - assert: "assert 200 == pm.response.get('status_code')"
```

How tests are executed
----------------------
- The framework parses the YAML into a dict: `{ 'config':..., 'test_steps':... }`.
- `get_testcase_data(filename)` normally reads the file content from Redis (populated by `case_data_init`) and returns parametrized test data for pytest.
- `send_request.send_request(case_dict)` performs request, logging, allure attachments, setup/teardown, extract/assert flows.

Why the demo included `FakeRedis`
---------------------------------
- Running a full Redis server may not be convenient for an initial demo or on CI without Docker.
- `FakeRedis` replicates the subset of Redis APIs the framework expects so `case_data_init()` and `get_testcase_data()` can be exercised without an external dependency.

How to switch from FakeRedis to real Redis (action items)
-------------------------------------------------------
1. Install and start Redis (Docker recommended). Example:

```bash
docker run -d --name redis -p 6379:6379 redis:7
```

2. Update `core/conf.toml` if you run Redis on non-default host/port or use a password.

3. Remove or revert test code that monkeypatches `redis_client` (search for `FakeRedis` or `monkeypatch.setattr(case_data_module, 'redis_client', fake)` in tests) so tests use the real `redis_client` implementation.

4. Optionally replace the test-time FakeRedis with a `pytest` fixture that starts/stops a real Redis container (requires Docker) or an ephemeral Redis server.

Common issues I encountered (you need to check/handle)
-----------------------------------------------------
- Redis not running → `redis.exceptions.ConnectionError` during pytest collection (framework attempts to read case-data from Redis). Solution: start Redis or use FakeRedis/test that reads YAML directly.
- File path differences on Windows: YAML filenames used by helpers are relative to `httpfpt/data/test_data/...`. Use `httpfpt_path.case_data_dir` to construct paths.
- `conftest.py` pytest hook deprecation warnings — resolved by switching to `@pytest.hookimpl(...)`.
- External network dependency: demo uses `jsonplaceholder.typicode.com`. If your environment blocks outbound network, replace with a local mock service or use recorded responses.

Best practices for writing testcases
----------------------------------
- Use unique `case_id` values across the project (the framework can verify duplicates via `case_id_unique_verify()`).
- Keep `config.request.env` consistent; use `core/run_env/*.env` for hosts and env-specific variables.
- Prefer clear `description` and `name` for readability in Allure/HTML reports.
- Use `teardown` assertions rather than inline asserts in code so the framework records and formats failures with context.
- Keep setup/teardown minimal and idempotent to avoid test flakiness.

Action items for you
--------------------
1. Install Redis (Docker or native) and confirm connectivity: `redis_client.ping()`.
2. Decide whether to (A) use Redis in CI/dev or (B) keep test suites that load YAML directly for simple tests.
3. If using Redis, remove `FakeRedis` references and rerun tests.
4. If you want a convenience fixture to start Redis for tests, I can add a `conftest.py` fixture that spins up a Docker container (requires Docker available where tests run).

If you want I can also:
- Add a `conftest.py` fixture to provide `FakeRedis` for tests that need the Redis API but not a real server.
- Add a Docker-compose file to bring up Redis for local development.

---
End of guide — follow these steps to author and run testcases. If you want, I can now add a Docker-compose file and a `conftest.py` Redis fixture next.

Single-API vs E2E: examples and explanation
-----------------------------------------

1) Single API test (one YAML step)

Use this when you want to test a single endpoint in isolation. Example (the `ticket_query` step is also included in `ticket_e2e.yaml`):

```yaml
config:
  allure:
    epic: ticket-system
    feature: single-api
    story: query-ticket
  request:
    env: dev.env
  module: ticket

test_steps:
  - name: 查询票
    case_id: ticket_query
    request:
      method: GET
      url: /posts/1
    teardown:
      - extract:
          key: ticketId
          type: cache
          jsonpath: $.json.id
      - assert: "assert 200 == pm.response.get('status_code')"
```

How to run single-API directly (no Redis):

```python
from httpfpt.common.yaml_handler import read_yaml
from httpfpt.core.path_conf import httpfpt_path
from httpfpt.common.send_request import send_request

case_file = httpfpt_path.case_data_dir
case_data = read_yaml(case_file, filename='test_project\\ticket_e2e_example.yaml')
step = case_data['test_steps'][0]
single_case = {'config': case_data['config'], 'test_steps': step}
send_request.send_request(single_case)
```

2) E2E flow (串联多个 API)

Use this when you need to execute a business flow composed of multiple APIs. The framework supports two primary ways to chain calls:
- extract variables into the cache (type: `cache`) in earlier steps, then reference them with `$var` in later requests; OR
- use `setup: testcase` to execute other case_ids (or update their request data) and extract variables from their responses.

Example file: `ticket_e2e.yaml` (added to the repo) contains four single-step APIs (`ticket_query`, `ticket_buy`, `ticket_payment`, `ticket_review`) and an `ticket_e2e` step that uses `setup` to call them in sequence.

Snippet (E2E `setup` usage):

```yaml
  - name: E2E: query->buy->pay->review
    case_id: ticket_e2e
    request:
      method: GET
      url: /posts/1
    setup:
      - testcase: ticket_query
      - testcase:
          case_id: ticket_buy
          response:
            - key: orderId
              jsonpath: $.json.id
      - testcase: ticket_payment
      - testcase: ticket_review
    teardown:
      - assert: "assert 200 == pm.response.get('status_code')"
```

Notes:
- `setup` entries are processed before the main `request` of the `ticket_e2e` step. Each `testcase` can be a string (case_id) or a dict that updates request data or defines which values to extract from that testcase's response.
- Use `response` within a `setup: testcase` dict to tell the framework to extract specific values from the executed testcase response and store them (usually in `cache`) for later use.
- Use `$varName` in later requests to substitute values extracted earlier via `teardown: extract` or `response` extraction in `setup`.

How to run the E2E example using Redis-backed helpers (recommended):

1. Start Redis and ensure `core/conf.toml` points to it.
2. Run `python httpfpt/run.py` which will call `case_data_init()` to populate Redis with YAMLs and then run pytest over testcases. OR just run pytest after Redis is populated:

```bash
python httpfpt/run.py
# or, if you only want to run the specific file after redis is populated:
pytest httpfpt/testcases/test_project/test_demo_api.py -q
```

If you prefer to run the E2E step directly without Redis (quick verification), you can build a `single_case` that contains the `ticket_e2e` step and run `send_request.send_request(single_case)`. However, note that `setup:testcase` uses redis to find the referenced case definitions; running the E2E `ticket_e2e` step without Redis will not resolve `setup: testcase` references — in that case prefer to run the individual steps sequentially in a custom script or use the FakeRedis approach shown in the demo tests.

Removing FakeRedis (when you adopt real Redis)
--------------------------------------------
- After you install and start real Redis, remove test monkeypatch references to `FakeRedis` in `httpfpt/testcases/...` so the tests and `case_data_init()` will use the real `redis_client` implementation.
- Run `python httpfpt/run.py` to populate Redis and execute tests using the framework's full capabilities.

----
Update complete: `ticket_e2e.yaml` added under `httpfpt/data/test_data/test_project/` and examples appended above.
