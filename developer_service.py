developers = [
    {"id": 1, "salary": 50000, "role": "Python Developer"},
    {"id": 2, "salary": 65000, "role": "Java Developer"},
    {"id": 3, "salary": 75000, "role": "Full Stack Developer"},
    {"id": 4, "salary": 80000, "role": "Data Engineer"},
]


def get_all_developers():
    """Returns all developers."""
    return developers


def get_developer_by_id(developer_id: int):
    """Returns a developer by ID, or None if not found."""
    for dev in developers:
        if dev["id"] == developer_id:
            return dev
    return None


def create_developer(salary: int, role: str):
    """Creates a new developer with the next available ID."""
    next_id = max((dev["id"] for dev in developers), default=0) + 1
    new_dev = {"id": next_id, "salary": salary, "role": role}
    developers.append(new_dev)
    return new_dev


def update_developer(developer_id: int, salary: int, role: str):
    """Updates an existing developer by ID, or returns None if not found."""
    dev = get_developer_by_id(developer_id)
    if not dev:
        return None
    dev["salary"] = salary
    dev["role"] = role
    return dev


def delete_developer(developer_id: int) -> bool:
    """Deletes a developer by ID. Returns True if removed."""
    for idx, dev in enumerate(developers):
        if dev["id"] == developer_id:
            developers.pop(idx)
            return True
    return False
