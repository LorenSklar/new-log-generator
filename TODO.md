# TODO.md - Development Roadmap

## Version Strategy

### Version 1.0 (Current)
- ✅ Generic, schema-driven architecture
- ✅ Single log entry generation
- ✅ Shopify domain implementation
- ✅ Field dependency handling
- ✅ Realistic error scenarios
- ✅ Field type registry pattern
- ✅ Schema validation at load time
- ✅ Modular conditional field resolvers

### Version 1.1 (Next)
- [ ] Multiple log entry generation
- [ ] File output (CSV/JSON)
- [ ] Basic error handling and validation
- [ ] Progress indicators for bulk generation

### Version 1.2 (Near Term)
- [ ] REST API endpoint
- [ ] Chunked file writing
- [ ] Custom error rate overrides
- [ ] Additional domains (social media, SaaS)

### Version 2.0 (Future)
- [ ] Streaming generation
- [ ] Time-based error patterns
- [ ] Webhook delivery simulation
- [ ] OAuth flow error scenarios
- [ ] Database integration

---

## Output Formats Implementation

### CSV Output
**What's needed:**
- [ ] `generate_csv_output(count: int, domain: str, output_file: str)` function
- [ ] CSV header generation from schema fields
- [ ] Row generation using existing `generate_log_entry()`
- [ ] Chunked writing for large datasets (memory efficiency)
- [ ] Progress indicator (e.g., "Generated 1000/10000 entries...")

**Implementation approach:**
```python
def generate_csv_output(count: int, domain: str, output_file: str):
    schema = load_domain_schema(domain)
    field_names = list(schema["fields"].keys())
    
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=field_names)
        writer.writeheader()
        
        for i in range(count):
            if i % 1000 == 0:  # Progress indicator
                print(f"Generated {i}/{count} entries...")
            
            log_entry = generate_log_entry(domain)
            writer.writerow(log_entry)
```

### JSON Output
**What's needed:**
- [ ] `generate_json_output(count: int, domain: str, output_file: str)` function
- [ ] JSON array structure with log entries
- [ ] Pretty-printed output for readability
- [ ] Chunked writing for large datasets
- [ ] Option for single entries vs. arrays

**Implementation approach:**
```python
def generate_json_output(count: int, domain: str, output_file: str, single_entries: bool = False):
    if single_entries:
        # One JSON object per line (JSONL format)
        with open(output_file, 'w') as f:
            for i in range(count):
                log_entry = generate_log_entry(domain)
                f.write(json.dumps(log_entry) + '\n')
    else:
        # Single JSON array
        entries = [generate_log_entry(domain) for _ in range(count)]
        with open(output_file, 'w') as f:
            json.dump(entries, f, indent=2)
```

---

## REST API Implementation

### Endpoint Design
**Base URL:** `/api/v1/logs`

**Endpoints:**
- `GET /api/v1/logs/single?domain=shopify` - Generate single log entry
- `POST /api/v1/logs/bulk` - Generate multiple entries with options
- `GET /api/v1/logs/domains` - List available domains
- `GET /api/v1/logs/schemas/{domain}` - Get domain schema

**What's needed:**
- [ ] FastAPI or Flask application setup
- [ ] Request/response models (Pydantic if using FastAPI)
- [ ] Error handling and validation
- [ ] Rate limiting (optional)
- [ ] CORS configuration
- [ ] Health check endpoint

**Example FastAPI implementation:**
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Log Generator API", version="1.0.0")

class BulkRequest(BaseModel):
    domain: str
    count: int
    format: str = "json"  # json, csv, jsonl

@app.get("/api/v1/logs/single")
async def get_single_log(domain: str = "shopify"):
    try:
        return generate_log_entry(domain)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/logs/bulk")
async def generate_bulk_logs(request: BulkRequest):
    # Implementation for bulk generation
    pass
```

---

## Testing Requirements

### Unit Tests
**Core Functions:**
- [ ] `test_load_domain_schema()` - Schema loading and validation
- [ ] `test_generate_field_value()` - Each field type generation
- [ ] `test_generate_conditional_field()` - Conditional field logic
- [ ] `test_generate_domain_specific_field()` - Domain-specific generation
- [ ] `test_generate_log_entry()` - End-to-end log generation

**Edge Cases:**
- [ ] Invalid domain names
- [ ] Malformed YAML schemas
- [ ] Missing required fields in schema
- [ ] Invalid field type configurations

### Integration Tests
**File Output:**
- [ ] `test_csv_output_generation()` - CSV file creation and content
- [ ] `test_json_output_generation()` - JSON file creation and content
- [ ] `test_chunked_writing()` - Large file generation
- [ ] `test_output_file_permissions()` - File system access

**API Endpoints:**
- [ ] `test_single_log_endpoint()` - Single log generation via API
- [ ] `test_bulk_log_endpoint()` - Bulk generation via API
- [ ] `test_invalid_requests()` - Error handling
- [ ] `test_rate_limiting()` - If implemented

### Performance Tests
**Load Testing:**
- [ ] `test_large_scale_generation()` - 10k+ log entries
- [ ] `test_memory_usage()` - Memory efficiency during bulk generation
- [ ] `test_api_response_times()` - API performance under load

### Schema Validation Tests
**YAML Schema:**
- [ ] `test_schema_field_validation()` - Required fields present
- [ ] `test_schema_type_validation()` - Valid field types
- [ ] `test_schema_dependency_validation()` - Field dependencies valid

---

## File Structure for New Features

```
src/
├── __init__.py
├── log_entry_generator.py      # ✅ Core generator (existing)
├── output_generators.py        # [ ] CSV/JSON output functions
├── api/                        # [ ] REST API implementation
│   ├── __init__.py
│   ├── main.py                # FastAPI/Flask app
│   ├── models.py              # Request/response models
│   └── routes.py              # API endpoints
└── utils/                      # [ ] Utility functions
    ├── __init__.py
    ├── file_utils.py          # File operations
    └── validation.py          # Schema validation

tests/
├── __init__.py
├── test_log_entry_generator.py # ✅ Core function tests
├── test_output_generators.py   # [ ] Output format tests
├── test_api.py                 # [ ] API endpoint tests
├── test_schemas.py             # [ ] Schema validation tests
└── test_performance.py         # [ ] Performance tests

scripts/
├── run.sh                      # ✅ Setup and execution
├── run_tests.sh                # [ ] Test execution
└── generate_logs.py            # [ ] CLI for bulk generation
```

---

## Implementation Priority

### High Priority (Version 1.1)
1. **Multiple log generation** - Core functionality
2. **CSV output** - Most common format for data analysis
3. **Basic error handling** - Production readiness
4. **Unit tests** - Code quality and reliability

### Medium Priority (Version 1.2)
1. **REST API** - Integration capabilities
2. **JSON output** - Alternative format
3. **Chunked writing** - Performance optimization
4. **Integration tests** - End-to-end validation

### Low Priority (Version 2.0)
1. **Additional domains** - Feature expansion
2. **Streaming generation** - Advanced use cases
3. **Time-based patterns** - Realistic scenarios
4. **Performance tests** - Optimization

---

## Dependencies to Add

### For Output Formats
- [ ] `csv` - Built-in Python module
- [ ] `json` - Built-in Python module

### For REST API
- [ ] `fastapi` - Modern, fast web framework
- [ ] `uvicorn` - ASGI server for FastAPI
- [ ] `pydantic` - Data validation (comes with FastAPI)

### For Testing
- [ ] `pytest` - Testing framework
- [ ] `pytest-asyncio` - Async test support
- [ ] `httpx` - HTTP client for testing

---

## Success Criteria

### Version 1.1 Complete When:
- [ ] Can generate 1000+ log entries without memory issues
- [ ] CSV output matches schema field order
- [ ] JSON output is valid and readable
- [ ] All core functions have unit tests
- [ ] Error handling covers common failure modes

### Version 1.2 Complete When:
- [ ] REST API responds in <100ms for single requests
- [ ] Bulk generation handles 10k+ entries efficiently
- [ ] API endpoints have integration tests
- [ ] File output supports chunked writing
- [ ] Schema validation prevents invalid configurations

### Version 2.0 Complete When:
- [ ] Supports 3+ domains with different schemas
- [ ] Streaming generation works for 100k+ entries
- [ ] Performance tests pass consistently
- [ ] All features have comprehensive test coverage
- [ ] Documentation covers all use cases 