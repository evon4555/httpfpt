#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# EXAMPLE TEST FILE - created by assistant
# Purpose: demonstrates populating test-case cache (FakeRedis) and using
# the framework's `get_testcase_data()` -> `send_request` flow.

import pytest

from httpfpt.common.send_request import send_request
from httpfpt.utils.request import case_data_parse as case_data_module
from httpfpt.utils.request.case_data_parse import get_testcase_data
from httpfpt.utils.request.case_data_parse import case_data_init


class FakeRedis:
    """A minimal in-memory Redis replacement for tests.

    NOTE: This class is only used in the example test to avoid requiring
    a running Redis server. When you adopt a real Redis, remove the
    monkeypatch usage and let the framework use `httpfpt.db.redis.redis_client`.
    """

    def __init__(self):
        self.store = {}
        self.prefix = 'httpfpt'
        self.token_prefix = f'{self.prefix}:token'
        self.cookie_prefix = f'{self.prefix}:cookie'
        self.case_data_prefix = f'{self.prefix}:case_data'
        self.case_id_file_prefix = f'{self.prefix}:case_id_file'

    def set(self, key, value, **kwargs):
        self.store[key] = value

    def get(self, key, logging=True):
        return self.store.get(key)

    def rset(self, key, value, **kwargs):
        self.store[key] = value

    def scan_iter(self, match='*'):
        prefix = match.rstrip('*')
        for k in list(self.store.keys()):
            if k.startswith(prefix):
                yield k

    def delete(self, key):
        if key in self.store:
            del self.store[key]

    def exists(self, key):
        return key in self.store

    def get_prefix(self, prefix):
        return [v for k, v in self.store.items() if k.startswith(prefix)]

    def delete_prefix(self, prefix, exclude=None):
        for k in list(self.store.keys()):
            if k.startswith(prefix):
                if not exclude or not k.startswith(exclude):
                    del self.store[k]


def test_demo_use_redis_backed_loading(monkeypatch):
    """Populate a fake redis, load case data via get_testcase_data, and run the case.

    This example looks up `demo_api_example.yaml` (the renamed example file).
    """
    fake = FakeRedis()
    monkeypatch.setattr(case_data_module, 'redis_client', fake)
    # Also patch the global redis client used by other modules (setup executor, etc.)
    import httpfpt.db.redis as redis_module
    monkeypatch.setattr(redis_module, 'redis_client', fake)
    # Patch modules that imported redis_client at import-time
    import httpfpt.utils.relate_testcase_executor as relate_module
    monkeypatch.setattr(relate_module, 'redis_client', fake)

    # Load both example files so we exercise the single API and the E2E example
    import os
    demo_path = os.path.abspath('httpfpt/data/test_data/test_project/demo_api_example.yaml')
    e2e_path = os.path.abspath('httpfpt/data/test_data/test_project/ticket_e2e_example.yaml')
    monkeypatch.setattr(case_data_module, 'search_all_case_data_files', lambda: [demo_path, e2e_path])

    case_data_init(pydantic_verify=False)
    # Populate case_id index used by relate_testcase (normally done in run.py)
    case_data_module.case_id_unique_verify()

    # Execute all cases from both files
    for filename in ('demo_api_example.yaml', 'ticket_e2e_example.yaml'):
        ddt_data, ids = get_testcase_data(filename=filename)
        for case_item in ddt_data:
            case = case_item
            if hasattr(case, 'args'):
                case = case.args[0]
            send_request.send_request(case)
