p = r"D:/testautomation/httpfpt/httpfpt/data/test_data/test_project/ticket_e2e_example.yaml"
with open(p, 'rb') as f:
    for i, b in enumerate(f, 1):
        if 68 <= i <= 86:
            print(f"{i:03d}: {b.rstrip()} -> {repr(b.rstrip())}")
