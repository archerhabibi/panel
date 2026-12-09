from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .validators import ListValidator


class Group(BaseModel):
    name: str = Field(min_length=3, max_length=64)
    # A group reaches the inbounds it lists (every host of those inbounds) and the hosts it lists (only those hosts).
    inbound_tags: list[str] | None = []
    host_ids: list[int] | None = []
    is_disabled: bool = False

    model_config = ConfigDict(from_attributes=True)


class GroupCreate(Group):
    inbound_tags: list[str] = []
    host_ids: list[int] = []

    @field_validator("inbound_tags", mode="after")
    @classmethod
    def inbound_tags_validator(cls, v):
        return ListValidator.remove_duplicates_preserve_order(v)

    @field_validator("host_ids", mode="after")
    @classmethod
    def host_ids_validator(cls, v):
        return ListValidator.remove_duplicates_preserve_order(v)

    @model_validator(mode="after")
    def at_least_one_host_or_inbound(self):
        if not self.inbound_tags and not self.host_ids:
            raise ValueError("you must select at least one host or inbound")
        return self


class GroupModify(Group):
    # None leaves the group's hosts as they are; a list (even an empty one) replaces them.
    host_ids: list[int] | None = None

    @field_validator("inbound_tags", mode="after")
    @classmethod
    def inbound_tags_validator(cls, v):
        return ListValidator.nullable_list(v, "inbound")

    @field_validator("host_ids", mode="after")
    @classmethod
    def host_ids_validator(cls, v):
        return None if v is None else ListValidator.remove_duplicates_preserve_order(v)


class GroupResponse(Group):
    id: int
    total_users: int = 0

    model_config = ConfigDict(from_attributes=True)


class GroupsResponse(BaseModel):
    groups: list[GroupResponse]
    total: int


class GroupSimple(BaseModel):
    """Lightweight group model with only id and name for performance."""

    id: int
    name: str
    model_config = ConfigDict(from_attributes=True)


class GroupsSimpleResponse(BaseModel):
    """Response model for lightweight group list."""

    groups: list[GroupSimple]
    total: int


class GroupSimpleSortField(str, Enum):
    id = "id"
    group_name = "name"


class SortDirection(str, Enum):
    asc = "asc"
    desc = "desc"


class GroupSimpleSortOption(str, Enum):
    id = "id"
    group_name = "name"
    desc_id = "-id"
    desc_group_name = "-name"

    @property
    def field(self) -> GroupSimpleSortField:
        return GroupSimpleSortField(self.value.lstrip("-"))

    @property
    def direction(self) -> SortDirection:
        return SortDirection.desc if self.value.startswith("-") else SortDirection.asc


class GroupListQuery(BaseModel):
    ids: list[int] | None = None
    offset: int | None = None
    limit: int | None = None


class GroupSimpleListQuery(BaseModel):
    ids: list[int] | None = None
    offset: int | None = None
    limit: int | None = None
    search: str | None = None
    sort: list[GroupSimpleSortOption] = Field(default_factory=list)
    all: bool = False

    @field_validator("sort", mode="before")
    @classmethod
    def validate_sort(cls, value):
        return ListValidator.normalize_enum_list_input(value, GroupSimpleSortOption)


class BulkGroup(BaseModel):
    group_ids: set[int]
    has_group_ids: set[int] = Field(default_factory=set)
    has_no_group: bool = False
    admins: set[int] = Field(default_factory=set)
    users: set[int] = Field(default_factory=set)
    dry_run: bool = False


class BulkGroupSelection(BaseModel):
    """Model for bulk group selection by IDs"""

    ids: set[int] = Field(default_factory=set)

    @field_validator("ids", mode="after")
    @classmethod
    def ids_validator(cls, v):
        return ListValidator.not_null_list(list(v), "group")


class RemoveGroupsResponse(BaseModel):
    """Response model for bulk group deletion"""

    groups: list[str]
    count: int


class BulkGroupsActionResponse(BaseModel):
    """Response model for bulk group actions."""

    groups: list[str]
    count: int
