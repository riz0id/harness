from enum import StrEnum


class Effect(StrEnum):
    NONE = "NONE"
    READ = "READ"
    WRITE = "WRITE"
    EXECUTE = "EXECUTE"
