import errno
import os
import random
import shutil

_ASCII_LETTERS = const("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")


def _get_candidate_name(size=8):
    return "".join(random.choice(_ASCII_LETTERS) for _ in range(size))


def _try(action, *args, **kwargs):
    try:
        action(*args, **kwargs)
        return True
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise e
    return False


def mkdtemp(suffix=None, prefix=None, dir=None):
    suffix = suffix or ""
    prefix = prefix or ""
    dir = "/tmp" if dir is None else dir

    _try(os.mkdir, dir)

    while True:
        name = _get_candidate_name()
        file = dir + "/" + prefix + name + suffix
        if _try(os.mkdir, file):
            return file


class TemporaryDirectory:
    def __init__(self, suffix=None, prefix=None, dir=None):
        self.name = mkdtemp(suffix, prefix, dir)

    def __repr__(self):
        return "<{} {!r}>".format(self.__class__.__name__, self.name)

    def __enter__(self):
        return self.name

    def __exit__(self, exc, value, tb):
        self.cleanup()

    def cleanup(self):
        _try(shutil.rmtree, self.name)
