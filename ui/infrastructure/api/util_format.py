from datetime import datetime


class Format:

    @staticmethod
    def toDatetime(date_time: str | None) -> datetime | None:
        return datetime.fromisoformat(date_time) if date_time else None
