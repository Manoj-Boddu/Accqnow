import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models import Item, SignalLog

# How long the receiver "pretends to work" for. Used in
# Question 1 to prove the caller is blocked until this
# finishes (i.e. the signal is synchronous).
HANDLER_SLEEP_SECONDS = 1.0


@receiver(post_save, sender=Item)
def item_post_save_receiver(sender, instance, created, **kwargs):
    """
    post_save receiver for Item.

    This single receiver is used to answer all three questions:

    Q1 (sync vs async): It sleeps for HANDLER_SLEEP_SECONDS before
        returning. In the test, we measure how long Item.save()
        takes. If save() does not return until at least
        HANDLER_SLEEP_SECONDS have passed, the signal must have
        been executed synchronously, blocking the caller.

    Q2 (same thread as caller?): It records threading.get_ident()
        in the SignalLog row it creates. The test compares this to
        the caller's threading.get_ident() captured just before
        instance.save() was called.

    Q3 (same DB transaction as caller?): It creates a SignalLog row
        using the default DB connection (no new transaction is
        started). In the test, instance.save() is wrapped in
        transaction.atomic() and then an exception is raised to
        force a rollback. If the SignalLog row created here is
        ALSO rolled back (i.e. it doesn't exist afterwards), that
        proves the signal handler's DB write is part of the same
        transaction as the caller.
    """
    time.sleep(HANDLER_SLEEP_SECONDS)

    SignalLog.objects.create(
        message=f"post_save fired for Item id={instance.pk} (created={created})",
        thread_id=str(threading.get_ident()),
    )

    # Helpful when running manually / for debugging:
    print(
        f"[signal] post_save handler ran for Item(id={instance.pk}) "
        f"on thread={threading.get_ident()} "
        f"in_atomic_block={connection.in_atomic_block}"
    )
