# Models — TripMate AI

## 1. Overview

The models package defines the data structures used for airport
resolution, research, and airport comparison.

We use Pydantic v2 for:

- Runtime data validation.
- Type safety and nested models.
- JSON serialization and deserialization.
- Structured LLM output.
- Consistent data contracts.

Models represent and validate data. They should not contain
API calls, database operations, caching, or workflow logic.

---

## 2. Folder Structure

```text
models/
├── __init__.py
├── airport.py
├── research.py
├── comparison.py
└── model.readme.md
```

---

## 3. Requirement Analysis

Before designing a model, identify the data required to
fulfill a business requirement.

| Business Requirement | Model |
|---|---|
| Represent airport information | Airport |
| Identify candidate airports for a journey | AirportRoute |
| Store individual research documents | SearchResult |
| Group airport research by category | AirportResearch |
| Represent tourist attractions | TouristAttraction |
| Represent vehicle rental facilities | RentalFacility |
| Represent hotels and resorts | Accommodation |
| Compare airport alternatives | AirportComparison |
| Return multiple airport comparisons | AirportComparisonResponse |

### Model Data Flow

```mermaid
flowchart TD
    A[Airport] --> B[AirportRoute]
    A --> D[AirportResearch]
    C[SearchResult] --> D
    D --> E[AirportComparison]
    F[TouristAttraction] --> E
    G[RentalFacility] --> E
    H[Accommodation] --> E
    E --> I[AirportComparisonResponse]
```

AirportResearch is transformed into AirportComparison
during comparison generation.

---

## 4. Airport Models

### File: airport.py

### Airport

Represents airport metadata retrieved from the airport dataset.

| Field | Purpose |
|---|---|
| iata_code | Three-letter airport identifier |
| name | Airport name |
| city | Associated city |
| area | Airport locality |
| state | State or region |
| country | Country |
| latitude | Optional geographical latitude |
| longitude | Optional geographical longitude |
| scheduled_service | Scheduled service dataset flag |
| airport_type | Airport classification |

### Important Design Decisions

#### IATA Code Validation

```python
iata_code: str = Field(
    min_length=3,
    max_length=3,
    pattern=r"^[A-Z]{3}$"
)
```

Ensures that an IATA code contains exactly three uppercase
English letters.

Examples:

- DEL: Valid
- GOI: Valid
- DELHI: Invalid
- D12: Invalid

This validates the format, not airport existence.

#### Immutable Airport Metadata

```python
model_config = ConfigDict(frozen=True)
```

Airport objects may be shared across multiple requests.

Freezing the model prevents accidental attribute modification
and allows safe reuse of airport metadata.

Note: frozen models do not guarantee deep immutability
when they contain mutable collections.

#### Optional Fields

```python
latitude: float | None = None
```

Missing information is represented using None instead of
inventing values.

---

### AirportRoute

Represents candidate source and destination airports.

```python
class AirportRoute(BaseModel):

    source: str
    destination: str

    source_airports: list[Airport]
    destination_airports: list[Airport]

    @property
    def requires_source_selection(self) -> bool:
        return len(self.source_airports) > 1

    @property
    def requires_destination_selection(self) -> bool:
        return len(self.destination_airports) > 1
```

### Business Rule

| Airport Count | Expected Behavior |
|---|---|
| 0 | Unresolved location |
| 1 | Automatic selection |
| More than 1 | User selection required |

### Why use @property?

The selection requirement depends on the number of airports.

Instead of storing a separate Boolean field, calculate it
from the existing airport list.

Benefits:

- Avoids redundant data.
- Prevents inconsistent state.
- O(1) time complexity for list length.
- Automatically reflects changes to the airport list.

Normal properties are not included in model_dump().
Use computed_field if serialization is required.

---

## 5. Research Models

### File: research.py

### SearchResult

Represents an individual document returned by an external
research provider.

```python
class SearchResult(BaseModel):

    title: str
    content: str
    url: str
    score: float | None = None
```

| Field | Purpose |
|---|---|
| title | Document title |
| content | Retrieved information |
| url | Evidence source |
| score | Optional relevance score |

### Why create a separate model?

Different research providers may return different response
formats.

SearchResult provides a common data structure, independent
of the external provider.

It also supports document ranking, deduplication, and
evidence traceability.

The relevance score does not represent factual accuracy.

---

### AirportResearch

Groups research documents for a particular airport.

```python
class AirportResearch(BaseModel):

    airport: Airport

    categories: dict[str, list[SearchResult]] = Field(
        default_factory=dict
    )

    failed_categories: list[str] = Field(
        default_factory=list
    )
```

### Why dictionary of lists?

An airport may have multiple research categories, and each
category may contain multiple documents.

Example:

```text
AirportResearch
├── Airport
├── Categories
│   ├── attractions
│   │   ├── SearchResult 1
│   │   └── SearchResult 2
│   ├── rentals_transport
│   │   └── SearchResult 1
│   └── accommodation
│       └── SearchResult 1
└── Failed Categories
```

Benefits:

- Flexible category structure.
- Average O(1) category lookup.
- Supports multiple documents.
- Preserves individual source URLs.
- Supports ranking and token optimization.

### Why failed_categories?

If accommodation research fails, successful attraction
and rental research should still be preserved.

```python
failed_categories = ["accommodation"]
```

An empty research result and a failed research operation
are not the same.

### Previous vs Current Approach

| Previous | Current |
|---|---|
| dict[str, str] | dict[str, list[SearchResult]] |
| Combined research text | Structured documents |
| Difficult document ranking | Individual relevance scores |
| Limited source tracking | Individual source URLs |

The current approach is more suitable for structured
research and LLM processing.

---

## 6. Comparison Models

### File: comparison.py

These models represent structured information generated
from airport research.

### TouristAttraction

```python
class TouristAttraction(BaseModel):

    name: str
    description: str
    distance_km: float | None = None
    source_url: str | None = None
```

Represents tourist attractions associated with an airport.

Distance is optional because reliable distance information
may not always be available.

### RentalFacility

```python
class RentalFacility(BaseModel):

    name: str

    vehicle_types: list[str] = Field(
        default_factory=list
    )

    price_per_day_inr: float | None = None
    source_url: str | None = None
```

Represents bike, scooty, car, and other rental facilities.

A list is used because one provider may offer multiple
vehicle types.

The INR suffix explicitly identifies the currency.

### Accommodation

```python
class Accommodation(BaseModel):

    name: str
    property_type: str
    price_per_night_inr: float | None = None
    source_url: str | None = None
```

Represents hotels, resorts, hostels, and other properties.

Prices are optional because they depend on availability,
season, and other factors.

Research prices are indicative, not confirmed booking quotes.

---

### AirportComparison

Combines relevant information into a single structured
airport comparison.

| Field | Purpose |
|---|---|
| iata_code | Airport identifier |
| airport_name | Airport name |
| area | Airport locality |
| summary | Concise airport overview |
| attractions | Tourist attractions |
| rentals | Rental facilities |
| accommodations | Hotels and resorts |
| transportation | Transportation options |
| advantages | Benefits of selecting the airport |
| disadvantages | Potential drawbacks |
| best_for | Suitable traveler categories |
| source_urls | Supporting evidence |
| research_incomplete | Indicates incomplete research |

### Why Nested Models?

```python
attractions: list[TouristAttraction]
rentals: list[RentalFacility]
accommodations: list[Accommodation]
```

Instead of storing unstructured dictionaries, each
collection follows a predefined model.

Benefits:

- Automatic nested validation.
- Reusability.
- Predictable response structure.
- Clear separation of responsibilities.

### Why Field Descriptions?

```python
attractions: list[TouristAttraction] = Field(
    default_factory=list,
    description="Return [] if unavailable. Never null."
)
```

Descriptions become part of the generated JSON Schema
and guide structured LLM output.

They are instructions, not validation guarantees.

An explicit null value will still fail validation for
a non-nullable list.

### Why research_incomplete?

Allows partial research results to be represented without
claiming that the comparison is complete.

This flag should reflect actual research and validation
status, not just the LLM's assessment.

---

### AirportComparisonResponse

```python
class AirportComparisonResponse(BaseModel):

    airports: list[AirportComparison]
```

Wraps multiple airport comparisons into a single response.

Benefits:

- Consistent top-level JSON object.
- Structured LLM output compatibility.
- Easier schema extension.
- Explicit response contract.

---

## 7. Model Relationships

```mermaid
classDiagram

    AirportRoute --> Airport

    AirportResearch --> Airport

    AirportResearch *-- SearchResult

    AirportComparison *-- TouristAttraction

    AirportComparison *-- RentalFacility

    AirportComparison *-- Accommodation

    AirportComparisonResponse *-- AirportComparison
```

All models inherit from Pydantic BaseModel.

Relationships between application models primarily use
composition and object references rather than inheritance.

---

## 8. Important Pydantic Features

| Feature | Purpose |
|---|---|
| BaseModel | Validation and serialization |
| Field | Constraints and field configuration |
| ConfigDict | Model-level configuration |
| default_factory=list | Independent empty list per instance |
| default_factory=dict | Independent empty dictionary per instance |
| @property | Calculated attributes |
| model_dump() | Convert model to dictionary |
| model_dump_json() | Convert model to JSON string |
| model_validate() | Validate dictionary and create model |
| model_json_schema() | Generate JSON Schema |
| model_copy() | Copy model instances |

### Required vs Optional Fields

```python
name: str                    # Required
price: float | None          # Required but nullable
price: float | None = None   # Optional and nullable
```

### Why default_factory?

```python
rentals: list[RentalFacility] = Field(
    default_factory=list
)
```

Creates an independent empty list for each instance.

It handles missing fields but does not automatically
convert explicit null values into empty lists.

---

## 9. Design Principles

| Principle | Application |
|---|---|
| Single Responsibility | Each model represents one data concept |
| Separation of Concerns | Airport, research, and comparison models are separated |
| DRY | Nested models are defined once and reused |
| Composition over Inheritance | Models contain other models |
| KISS | Use simple data structures where sufficient |
| Fail Fast | Reject invalid data during validation |
| Immutability | Protect shared airport metadata |

---

## 10. Alternative Approaches

| Approach | Advantage | Limitation |
|---|---|---|
| Dictionary | Simple and flexible | No automatic runtime validation |
| TypedDict | Static type checking | No runtime validation |
| Dataclass | Lightweight and built-in | Manual validation |
| Pydantic | Validation, serialization, JSON Schema | Additional validation overhead |

### Why Pydantic?

The application processes external API responses,
nested data, and LLM-generated output.

Pydantic provides the required validation and schema
generation without implementing these features manually.

### Other Possible Improvements

| Current Approach | Alternative | When to Use |
|---|---|---|
| str for URLs | HttpUrl | Stronger URL validation |
| str for categories | Enum | Fixed category values |
| float for prices | Decimal | Precise financial calculations |
| bool research status | Enum or Literal | Multiple research states |
| list | tuple | Stronger collection immutability |
| @property | computed_field | Serialize calculated attributes |

Introduce alternatives only when required.

---

## 11. Model Optimizations

| Optimization | Benefit |
|---|---|
| Frozen Airport objects | Safe metadata reuse |
| Calculated properties | Avoid redundant state |
| Dictionary-based categories | Efficient category lookup |
| Nested models | Reusable validation |
| Optional fields | Avoid fabricated information |
| Collection size constraints | Limit validated response size |
| Concise field descriptions | Reduce schema token overhead |
| Selective serialization | Reduce unnecessary payload size |

### Recommended Additional Constraints

```python
distance_km: float | None = Field(
    default=None,
    ge=0
)
```

```python
latitude: float | None = Field(
    default=None,
    ge=-90,
    le=90
)
```

```python
longitude: float | None = Field(
    default=None,
    ge=-180,
    le=180
)
```

```python
attractions: list[TouristAttraction] = Field(
    default_factory=list,
    max_length=3
)
```

These are optional improvements, not existing constraints.

Collection limits reject oversized values rather than
automatically truncating them.

---

## 12. Naming and Consistency

- Use PascalCase for class names.
- Use snake_case for field names.
- Use plural names for collections.
- Include measurement units in field names.
- Maintain one canonical definition per model.

### Required Cleanup

| Existing | Recommended |
|---|---|
| require_source_selection | requires_source_selection |
| accommodation | accommodations |
| price_per_day | price_per_day_inr |
| price_per_night | price_per_night_inr |
| wesite | source_url |
| Duplicate AirportResearch | Keep research.py version |
| Duplicate AirportComparison | Keep latest comparison.py version |

Note: source_url represents supporting evidence.
An official website should use a separate website_url field
if required.

Renaming fields requires updating existing consumers.

---

## 13. Testing Checklist

- [ ] Valid airport creation.
- [ ] Invalid IATA code rejection.
- [ ] Frozen airport attribute modification rejection.
- [ ] Airport selection properties.
- [ ] Independent default lists and dictionaries.
- [ ] Nested model validation.
- [ ] Optional field handling.
- [ ] Explicit null collection rejection.
- [ ] Serialization and deserialization.
- [ ] Partial research representation.

---

## Summary

The models package provides validated and reusable data
structures for airport metadata, research evidence,
and structured airport comparisons.

Keep models simple, consistent, independently testable,
and focused on data representation.

**Language:** Python 3.10+

**Library:** Pydantic v2

**Status:** Recommended consolidated model design.
Proposed improvements require compatibility testing.