import random
from datetime import datetime, timedelta
import pandas as pd

random.seed(42)
rows = []
start = datetime(2026, 11, 1, 9, 0, 0)
event_id = 1

channels = ["paid_social", "organic_search", "email", "direct"]
devices = ["mobile", "desktop"]
steps = ["view", "add_to_cart", "begin_checkout", "purchase"]

for s in range(1, 1501):
    session_id = f"session_{s}"
    user_id = f"user_{random.randint(1, 900)}"
    channel = random.choice(channels)
    device = random.choices(devices, weights=[0.65, 0.35])[0]
    t = start + timedelta(minutes=random.randint(0, 20000))

    # Step 1: view
    rows.append([event_id, user_id, session_id, t, "view", device, channel, 0.0])
    event_id += 1

    # Step 2: add_to_cart
    if random.random() < 0.45:
        t += timedelta(minutes=2)
        rows.append([event_id, user_id, session_id, t, "add_to_cart", device, channel, 0.0])
        event_id += 1

        # Step 3: begin_checkout
        if random.random() < 0.55:
            t += timedelta(minutes=3)
            rows.append([event_id, user_id, session_id, t, "begin_checkout", device, channel, 0.0])
            event_id += 1

            # Bug 1: duplicate mobile checkout retries
            if device == "mobile" and random.random() < 0.25:
                rows.append([event_id, user_id, session_id, t + timedelta(seconds=1), "begin_checkout", device, channel, 0.0])
                event_id += 1

            # Bug 2: mobile checkout converts much less than desktop
            buy_prob = 0.25 if device == "mobile" else 0.65
            if random.random() < buy_prob:
                t += timedelta(minutes=2)
                # Bug 3: payment redirect wipes out UTM on some purchases
                utm = None if (channel == "paid_social" and random.random() < 0.35) else channel
                order_val = round(random.uniform(25, 120), 2)
                rows.append([event_id, user_id, session_id, t, "purchase", device, utm, order_val])
                event_id += 1

df = pd.DataFrame(rows, columns=[
    "event_id", "user_id", "session_id", "event_timestamp",
    "step", "device", "utm_source", "order_value"
])
df.to_csv("events.csv", index=False)
print("Saved events.csv with", len(df), "rows")
