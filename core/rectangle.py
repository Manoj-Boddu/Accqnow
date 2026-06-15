class Rectangle:
    """
    A simple Rectangle that can be iterated over.

    Requirements (from the assignment):
    1. An instance requires length: int and width: int to initialize.
    2. An instance of Rectangle can be iterated over.
    3. Iterating over an instance first yields its length in the
       format {'length': <VALUE_OF_LENGTH>}, followed by its width
       in the format {'width': <VALUE_OF_WIDTH>}.
    """

    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        # Using a generator keeps this simple and gives us a fresh
        # iterator each time __iter__ is called, so the Rectangle
        # instance can be iterated over multiple times.
        yield {'length': self.length}
        yield {'width': self.width}


if __name__ == '__main__':
    # Quick manual demonstration.
    rect = Rectangle(length=10, width=5)

    for item in rect:
        print(item)

    # Expected output:
    # {'length': 10}
    # {'width': 5}

    # Confirm it can be iterated more than once.
    print(list(rect))
