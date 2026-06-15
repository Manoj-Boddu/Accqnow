# AccuKnox Django Trainee — Assignment Solution

This Django project answers the three Django Signals questions and
implements the custom `Rectangle` class from the "Custom Classes in
Python" topic.

## How to run

```bash
python -m venv venv
source venv/bin/activate          # On Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py test core
```

All tests are in `core/tests.py`. Running `python manage.py test core`
will execute and PASS all of them, which is the "proof" requested for
each question.

You can also run the Rectangle demo directly:

```bash
python core/rectangle.py
```

---

## Topic: Django Signals

All three answers are demonstrated using a single `post_save` signal
receiver, `item_post_save_receiver`, defined in `core/signals.py` and
connected via `core/apps.py` (`CoreConfig.ready()`).

The receiver does three things whenever an `Item` is saved:
1. Sleeps for 1 second (`HANDLER_SLEEP_SECONDS`).
2. Creates a `SignalLog` row recording the current thread id.
3. Prints debug info (thread id + whether it's inside an atomic block).

### Question 1 — Are signals executed synchronously or asynchronously by default?

**Answer: Synchronously.**

**Proof:** `test_q1_signals_are_executed_synchronously` in
`core/tests.py`. We time how long `Item.objects.create()` takes.
Because the `post_save` receiver sleeps for 1 second *before*
returning, and `.create()` does not return until the receiver has
finished, the measured elapsed time is `>= 1 second`. If signals were
asynchronous (e.g. dispatched to a background thread/queue and
forgotten about), `.create()` would return almost instantly
regardless of what the receiver does. The fact that the caller is
*blocked* by the receiver's work proves signals run synchronously.

```python
start = time.monotonic()
Item.objects.create(name="sync-test-item")
elapsed = time.monotonic() - start
assert elapsed >= HANDLER_SLEEP_SECONDS  # passes
```

### Question 2 — Do signals run in the same thread as the caller?

**Answer: Yes, by default.**

**Proof:** `test_q2_signals_run_in_the_same_thread_as_caller` in
`core/tests.py`. The test records `threading.get_ident()` of the
calling (test) thread. The signal receiver independently records its
own `threading.get_ident()` into a `SignalLog` row. The test then
asserts these two thread ids are equal. Since no new thread is
spawned, the receiver runs inline, on the same thread that called
`.save()`.

### Question 3 — Do signals run in the same DB transaction as the caller, by default?

**Answer: Yes.**

**Proof:** `test_q3_signals_run_in_the_same_db_transaction_as_caller`
in `core/tests.py`. We open `transaction.atomic()`, create an `Item`
inside it (which fires the signal and writes a `SignalLog` row), then
deliberately raise an exception to force the *entire* atomic block to
roll back.

- If the signal's `SignalLog` write happened in a **separate**
  transaction/connection, it would survive this rollback.
- Instead, after the rollback, **neither** the `Item` **nor** the
  `SignalLog` row exists.

This proves the signal handler's database write was part of the same
transaction as the caller — when the outer transaction rolled back,
it took the signal's write down with it.

---

## Topic: Custom Classes in Python — `Rectangle`

Implemented in `core/rectangle.py`.

```python
rect = Rectangle(length=10, width=5)

for item in rect:
    print(item)

# Output:
# {'length': 10}
# {'width': 5}
```

`__iter__` is implemented as a generator that first `yield`s
`{'length': <length>}` and then `{'width': <width>}`, satisfying all
three requirements:

1. `Rectangle(length: int, width: int)` — required constructor args.
2. The instance is iterable (`__iter__` is defined).
3. Iteration yields `{'length': ...}` first, then `{'width': ...}`.

Because `__iter__` is a generator function, calling `iter()` on the
same `Rectangle` instance multiple times produces a fresh generator
each time, so the instance can be iterated over repeatedly (verified
in `test_rectangle_can_be_iterated_multiple_times`).

Tests for this are in `RectangleTests` within `core/tests.py`.
