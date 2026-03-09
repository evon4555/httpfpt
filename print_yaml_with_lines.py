p = r"D:/testautomation/httpfpt/httpfpt/data/test_data/test_project/ticket_e2e.yaml"
with open(p, encoding='utf-8') as f:
    for i, l in enumerate(f, 1):
        print(f"{i:03d}: {l.rstrip()}")
