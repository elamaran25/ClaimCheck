"""Versioned extraction and claim contracts. No inference or claim decisions."""

import json
from datetime import date
from pathlib import Path
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Text = Annotated[str, StringConstraints(pattern=r"\S")]
Paise = Annotated[int, Field(ge=0, le=9007199254740991)]
Quantity = Annotated[str, StringConstraints(pattern=r"^[0-9]+(\.[0-9]+)?$")]
T = TypeVar("T")


class Read(Record, Generic[T]):
    state: Literal["read"]
    raw: Text
    value: T


class Absent(Record):
    state: Literal["absent"]
    raw: None
    value: None


class Uncertain(Record):
    state: Literal["unreadable", "ambiguous", "conflicting"]
    raw: Text | None
    value: None


class ReadText(Read[Text]):
    pass


class ReadDate(Read[date]):
    pass


class ReadMoney(Read[Paise]):
    pass


class ReadQuantity(Read[Quantity]):
    pass


Printed = Annotated[ReadText | Absent | Uncertain, Field(discriminator="state")]
Day = Annotated[ReadDate | Absent | Uncertain, Field(discriminator="state")]
Money = Annotated[ReadMoney | Absent | Uncertain, Field(discriminator="state")]
Count = Annotated[ReadQuantity | Absent | Uncertain, Field(discriminator="state")]


class Item(Record):
    description: Printed
    quantity: Count
    unit_price: Money
    amount: Money


class Medicine(Record):
    name: Printed
    strength: Printed
    quantity: Count


class Known(Record):
    patient_name: Printed
    encounter_id: Printed
    hospital: Printed
    continuation: Literal["first", "continued", "unknown"]


class Bill(Known):
    type: Literal["bill"]
    invoice_id: Printed
    invoice_date: Day
    service_start: Day
    service_end: Day
    items: list[Item]
    subtotal: Money
    discount: Money
    tax: Money
    total: Money


class Prescription(Known):
    type: Literal["prescription"]
    prescribed_on: Day
    prescriber: Printed
    medicines: list[Medicine]


class Report(Known):
    type: Literal["report"]
    report_id: Printed
    test_name: Printed
    collected_on: Day
    reported_on: Day


class Discharge(Known):
    type: Literal["discharge_summary"]
    admitted_on: Day
    discharged_on: Day
    references: list[Printed]


class Unknown(Record):
    type: Literal["unknown"]
    reason: Literal["unsupported", "unreadable", "uncertain"]


class Page(Record):
    page_id: Text
    file_id: Text
    page_number: Annotated[int, Field(ge=1)]
    extraction: Annotated[
        Bill | Prescription | Report | Discharge | Unknown, Field(discriminator="type")
    ]


class Claim(Record):
    version: Literal["1.0"]
    claim_id: Text
    pages: Annotated[list[Page], Field(min_length=1)]

    @model_validator(mode="after")
    def unique_sources(self):
        ids = set()
        locations = set()
        for page in self.pages:
            location = (page.file_id, page.page_number)
            if page.page_id in ids or location in locations:
                raise ValueError("Duplicate page ID or source location")
            ids.add(page.page_id)
            locations.add(location)
        return self


def export():
    directory = Path(__file__).resolve().parents[1] / "schemas" / "v1"
    directory.mkdir(parents=True, exist_ok=True)
    for model in (Page, Claim):
        schema = model.model_json_schema()
        schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        target = directory / f"{model.__name__.lower()}.schema.json"
        target.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    export()
