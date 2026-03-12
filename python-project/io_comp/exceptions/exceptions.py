class PersonNotFoundException(Exception):
    def __init__(self, person_name: str):
        super().__init__(f"Person '{person_name}' not found in calendar")
        self.person_name = person_name


class InvalidDurationException(Exception):
    pass


class InvalidEventException(Exception):
    pass