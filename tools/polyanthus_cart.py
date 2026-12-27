"""Read the verified Phase 3 image without importing all earlier build tools."""
from . import checkpoint
r=checkpoint.r
ROOT=r.WORK/'polyanthus'
SHA='f02e8f07ba80c8fa34c9d4a0ad43220959ba4abab3edc8e02e9973d905200ffe'


def read():
    return checkpoint.staged('Polyanthus',SHA)
