import threading
import time

from django.db import transaction
from django.test import TestCase

from core.models import Item, SignalLog
from core.rectangle import Rectangle
from core.signals import HANDLER_SLEEP_SECONDS


class DjangoSignalTests(TestCase):
    """
    Tests that conclusively prove the default behaviour of Django's
    post_save signal for the three questions asked in the
    assignment.
    """

    def test_q1_signals_are_executed_synchronously(self):
        """
        Question 1: By default, are Django signals executed
        synchronously or asynchronously?

        Answer: SYNCHRONOUSLY.

        Proof: Our post_save receiver (item_post_save_receiver)
        sleeps for HANDLER_SLEEP_SECONDS before returning. We time
        how long Item.objects.create() takes. If signals were
        asynchronous (e.g. fired in a background thread/task and
        save() returned immediately), the elapsed time would be
        close to 0. Instead, save() does not return until the
        receiver has finished sleeping, so the elapsed time is
        >= HANDLER_SLEEP_SECONDS. This proves save() BLOCKS on the
        signal handler, i.e. signals run synchronously.
        """
        start = time.monotonic()
        Item.objects.create(name="sync-test-item")
        elapsed = time.monotonic() - start

        self.assertGreaterEqual(
            elapsed,
            HANDLER_SLEEP_SECONDS,
            msg=(
                "Item.save() returned before the post_save receiver "
                "finished sleeping. If signals were asynchronous, "
                "save() would return almost immediately."
            ),
        )

    def test_q2_signals_run_in_the_same_thread_as_caller(self):
        """
        Question 2: Do Django signals run in the same thread as the
        caller?

        Answer: YES, by default.

        Proof: We capture threading.get_ident() of the calling
        (test) thread right before calling save(). The post_save
        receiver records its own threading.get_ident() into a
        SignalLog row. We then assert that both thread ids are
        identical, proving the receiver executed on the same thread
        as the caller (no new thread/worker was spawned).
        """
        caller_thread_id = threading.get_ident()

        item = Item.objects.create(name="thread-test-item")

        log_entry = SignalLog.objects.filter(
            message__contains=f"Item id={item.pk}"
        ).latest('id')

        self.assertEqual(
            str(caller_thread_id),
            log_entry.thread_id,
            msg=(
                "The post_save receiver ran on a different thread "
                "than the caller."
            ),
        )

    def test_q3_signals_run_in_the_same_db_transaction_as_caller(self):
        """
        Question 3: By default, do Django signals run in the same
        database transaction as the caller?

        Answer: YES.

        Proof: We open an explicit transaction with
        transaction.atomic(), create an Item inside it (which
        triggers the post_save receiver, which itself writes a
        SignalLog row), and then deliberately raise an exception to
        roll back the ENTIRE transaction.

        If the signal handler's SignalLog write were in a SEPARATE
        transaction, it would survive the rollback and the
        SignalLog row would still exist afterwards.

        Because Django signals (by default) do not open a new
        transaction/connection, the SignalLog write happens inside
        the same outer transaction as the Item creation. When that
        outer transaction is rolled back, BOTH the Item and the
        SignalLog row are rolled back together - proving they share
        the same database transaction.
        """
        marker_name = "transaction-test-item"
        captured_item_pk = {}

        class IntentionalRollback(Exception):
            """Used purely to trigger a rollback of the atomic block."""
            pass

        try:
            with transaction.atomic():
                item = Item.objects.create(name=marker_name)
                captured_item_pk['pk'] = item.pk

                # Sanity check: while *inside* the transaction, the
                # signal handler's write should be visible.
                self.assertTrue(
                    SignalLog.objects.filter(
                        message__contains=f"Item id={item.pk}"
                    ).exists(),
                    msg="SignalLog row was not created inside the transaction.",
                )

                # Force a rollback of everything done in this
                # atomic block, including whatever the signal did.
                raise IntentionalRollback()
        except IntentionalRollback:
            pass

        # After the rollback, NEITHER the Item NOR the SignalLog
        # row created by its signal handler should exist - because
        # they were part of the same transaction.
        self.assertFalse(
            Item.objects.filter(name=marker_name).exists(),
            msg="Item survived the rollback (unexpected).",
        )
        self.assertFalse(
            SignalLog.objects.filter(
                message__contains=f"Item id={captured_item_pk['pk']}"
            ).exists(),
            msg=(
                "SignalLog row created by the signal handler survived "
                "the rollback. This would mean the signal ran in a "
                "DIFFERENT transaction than the caller."
            ),
        )


class RectangleTests(TestCase):
    """
    Tests for the custom Rectangle class (Topic: Custom Classes in
    Python).
    """

    def test_rectangle_requires_length_and_width(self):
        rect = Rectangle(length=10, width=5)
        self.assertEqual(rect.length, 10)
        self.assertEqual(rect.width, 5)

    def test_rectangle_iteration_order_and_format(self):
        rect = Rectangle(length=10, width=5)

        items = list(rect)

        self.assertEqual(items, [{'length': 10}, {'width': 5}])

    def test_rectangle_can_be_iterated_multiple_times(self):
        rect = Rectangle(length=7, width=3)

        first_pass = list(rect)
        second_pass = list(rect)

        self.assertEqual(first_pass, [{'length': 7}, {'width': 3}])
        self.assertEqual(second_pass, [{'length': 7}, {'width': 3}])
