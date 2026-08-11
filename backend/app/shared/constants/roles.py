from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    REVIEWER = "reviewer"
    USER = "user"


class ProjectRole(str, Enum):
    OWNER = "owner"
    MAINTAINER = "maintainer"
    MEMBER = "member"
    VIEWER = "viewer"
