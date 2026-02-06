

from typing import Any


class RandomList(list[Any]):

    @property
    def random_item(self):
        import random
        return random.choice(self)

    def shuffle(self):
        import random
        random.shuffle(self)
        return self

    def unique(self):
        unique_items = list(dict.fromkeys(self))
        self.clear()
        self.extend(unique_items)
        return self

    def random_sample(self, k):
        import random
        return RandomList(random.sample(self, min(k, len(self))))

    def random_remove(self):
        if not self:
            return
        import random
        self.pop(random.randrange(len(self)))

    def copy(self):
        return RandomList(super().copy())
