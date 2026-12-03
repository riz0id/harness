class ParsingError(Exception):
    message: str
    s: str
    position: int
