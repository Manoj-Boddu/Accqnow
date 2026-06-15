from django.db import models


class Item(models.Model):
    """
    A simple model whose post_save signal we use to demonstrate
    the synchronous / threading / transactional behaviour of
    Django signals.
    """
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class SignalLog(models.Model):
    """
    Every time the post_save signal handler for Item runs, it
    writes a row here. This lets us prove:

    - That the handler ran (and when, relative to the caller).
    - Which thread it ran on.
    - Whether its DB write is part of the same transaction as
      the caller (Question 3).
    """
    message = models.CharField(max_length=255)
    thread_id = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.message} (thread={self.thread_id})"
