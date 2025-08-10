# Generic Log Entry Generator

**A schema-driven tool for generating realistic log entries across multiple domains with configurable error rates and rich metadata.**

## Overview

Generic Log Entry Generator helps developers and engineers quickly create synthetic log data for a variety of domains such as e-commerce, social media, SaaS, and more. The logs include realistic data fields, timestamps, and error scenarios modeled after common real-world issues like authentication failures, rate limiting, validation errors, and partial failures.

Designed with flexibility in mind, the tool allows users to specify domains, customize error distributions, and generate logs in multiple formats suitable for ingestion into databases or analysis tools.

## Key Features

* **Schema-Driven Architecture**: All configuration externalized to YAML files - no hardcoded logic
* **Pluggable Field Type Registry**: Add new field types without modifying core code using decorators
* **Multi-Domain Support**: Currently supports Shopify, easily extensible to social media, SaaS, etc.
* **Realistic Data Generation**: Uses Faker library for plausible timestamps, UUIDs, and domain-specific data
* **Configurable Error Rates**: Fine-tune log level distributions and error type weights
* **Dynamic Field Generation**: Fields generated based on schema definitions and dependencies
* **Schema Validation**: Comprehensive validation at load time prevents runtime configuration errors
* **Extensible Design**: Add new domains and field types without touching existing code

## Architecture

The generator uses a two-pass approach with a pluggable field type registry:

1. **First Pass**: Generate independent fields (timestamp, level, request_id, etc.)
2. **Second Pass**: Generate conditional fields that depend on other fields (status_code, response_time, etc.)

### Field Type Registry

The system uses a decorator-based registry pattern for field generation, making it truly extensible:

```python
@register_field_generator("resolve_status_code")
def resolve_status_code(level: str, schema: Dict, log_entry: Dict) -> int:
    """Resolve status code based on log level."""
    return random.choice(schema["status_codes"][level])
```

New field types can be added by simply creating resolver functions and decorating them with `@register_field_generator("resolve_field_name")`.

### Field Types

Each field in the schema has a type definition:

- `"iso8601"` - ISO 8601 timestamp
- `"uuid"` - Unique request ID
- `"weighted_choice"` - Random selection with integer weights
- `"choice:pool_name"` - Random selection from data pool
- `"conditional:field_name"` - Value depends on another field
- `"domain_specific:type"` - Domain-specific generation logic
- `"static:value"` - Fixed value

### Schema Validation

All schemas are validated at load time to catch configuration errors early:
- Required sections (fields, log_levels, error_types, etc.)
- Field reference validation (choice pools, conditional dependencies)
- Type consistency checks

## Project Structure

```
new-log-generator/
├── src/
│   ├── __init__.py
│   └── log_entry_generator.py    # Core generic generator
├── schemas/
│   └── shopify.yaml              # Shopify domain schema
├── tests/                        # Test files
├── requirements.txt               # Python dependencies
├── run.sh                        # Setup and execution script
└── README.md
```

## Installation

1. Clone the repository
2. Run the setup script:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

This will:
- Create a Python virtual environment
- Install dependencies (Faker, PyYAML)
- Run the log generator

## Usage

### Generate a Single Log Entry

```bash
python3 src/log_entry_generator.py
```

### Python API

```python
from src.log_entry_generator import generate_log_entry

# Generate Shopify log entry
log_entry = generate_log_entry("shopify")

# Generate log entry for any domain
log_entry = generate_log_entry("social_media")  # When implemented
```

## Schema Configuration

Each domain has a YAML schema file defining:

- **Field Definitions**: What fields to generate and how
- **Data Pools**: Lists of endpoints, methods, user agents, etc.
- **Weights**: Log level and error type distributions
- **Mappings**: Status codes, response times, rate limits by condition
- **Templates**: Request body and error message templates

### Example Schema Structure

```yaml
domain: shopify
fields:
  timestamp: "iso8601"
  level: "weighted_choice"
  endpoint: "choice:endpoints"
  status_code: "conditional:level"
  # ... more fields

log_levels: ["INFO", "WARN", "ERROR", "DEBUG"]
log_level_weights: [60, 25, 10, 5]

endpoints:
  - "/admin/api/2023-10/products.json"
  - "/admin/api/2023-10/orders.json"
```

## Adding New Domains

To add a new domain (e.g., social media):

1. Create `schemas/social_media.yaml`
2. Define field types, data pools, and weights
3. No code changes required!

## Current Status

- ✅ Generic, schema-driven architecture
- ✅ Shopify domain implementation
- ✅ Single log entry generation
- ✅ Proper field dependency handling
- ✅ Realistic error scenarios and data

## Roadmap

- [ ] Multiple log entry generation
- [ ] File output (JSON/CSV)
- [ ] Chunked writing for large datasets
- [ ] Progress indicators
- [ ] Streaming generation
- [ ] Additional domains (social media, SaaS)
- [ ] Time-based error patterns
- [ ] Webhook delivery simulation

## Dependencies

- **Python**: 3.11+ (3.13 preferred)
- **Faker**: Realistic fake data generation
- **PyYAML**: YAML configuration parsing

## Contributing

Contributions and feedback are welcome. Please open issues or pull requests on GitHub.

## License

This project is licensed under the **Apache License 2.0**. See the [LICENSE](LICENSE) file for details. 