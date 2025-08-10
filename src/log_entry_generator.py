#!/usr/bin/env python3
"""
Generic Log Entry Generator

A schema-driven tool for generating realistic log entries across multiple domains.
"""

import random
import yaml
from faker import Faker

# Initialize Faker for realistic data generation
faker = Faker()



# ============================================================================
# FIELD TYPE REGISTRY SYSTEM
# ============================================================================
# This system allows new field types to be added without modifying core logic.
# Each field type gets its own resolver function that's automatically called
# when processing conditional fields.

# Maps field type names to their resolver functions
FIELD_GENERATORS: dict[str, callable] = {}

def register_field_generator(field_type: str):
    """Decorator to register a field generator function in the registry."""
    def decorator(func: callable):
        FIELD_GENERATORS[field_type] = func
        return func
    return decorator

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================
# Helper functions used throughout the generation process

def is_success_level(level: str) -> bool:
    """Check if a log level represents a successful operation."""
    return level in ["INFO", "DEBUG"]

# ============================================================================
# SCHEMA VALIDATION & LOADING
# ============================================================================
# Ensures schema files are properly formatted and contain all required sections
# before attempting to generate log entries

def validate_schema(schema: dict[str, any]) -> None:
    """Validate that the schema has all required components."""
    required_sections = ["fields", "log_levels", "log_level_weights", "error_types", "error_type_weights"]
    
    for section in required_sections:
        if section not in schema:
            raise ValueError(f"Schema missing required section: {section}")
    
    # Validate field configurations
    for field_name, field_config in schema["fields"].items():
        if not isinstance(field_config, str):
            raise ValueError(f"Field '{field_name}' missing string configuration")
        
        # Validate field type syntax
        if field_config.startswith("choice:"):
            pool_name = field_config.split(":", 1)[1]
            if pool_name not in schema:
                raise ValueError(f"Field '{field_name}' references unknown pool: {pool_name}")
        
        elif field_config.startswith("conditional:"):
            condition_field = field_config.split(":", 1)[1]
            if condition_field not in schema["fields"]:
                raise ValueError(f"Field '{field_name}' references unknown condition field: {condition_field}")

def load_domain_schema(domain: str) -> dict[str, any]:
    """Load and validate the schema configuration for a specific domain."""
    try:
        with open(f"schemas/{domain}.yaml", "r") as file:
            schema = yaml.safe_load(file)
        
        validate_schema(schema)
        return schema
    
    except FileNotFoundError:
        raise ValueError(f"Schema file for domain '{domain}' not found")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in schema file: {e}")

# ============================================================================
# MAIN LOG ENTRY GENERATION
# ============================================================================
# Core function that orchestrates the two-pass generation process:
# 1. First pass: Generate independent fields (timestamp, level, request_id, etc.)
# 2. Second pass: Generate conditional fields that depend on other fields

def generate_log_entry(domain: str) -> dict[str, any]:
    """Generate a single log entry for the specified domain using its schema."""
    schema = load_domain_schema(domain)
    
    # Start with empty log entry
    log_entry = {}
    
    # First pass: generate independent fields
    for field_name, field_config in schema["fields"].items():
        if not field_config.startswith("conditional:") and not field_config.startswith("domain_specific:"):
            log_entry[field_name] = generate_field_value(field_name, field_config, schema)
    
    # Second pass: generate conditional fields that depend on other fields
    for field_name, field_config in schema["fields"].items():
        if field_config.startswith("conditional:"):
            log_entry[field_name] = generate_conditional_field(field_name, field_config, schema, log_entry)
        elif field_config.startswith("domain_specific:"):
            log_entry[field_name] = generate_domain_specific_field(field_name, field_config, schema, log_entry)
    
    return log_entry

# ============================================================================
# FIELD VALUE GENERATION
# ============================================================================
# Handles the first pass: generating independent field values based on their type
# Field types include: iso8601, uuid, weighted_choice, choice, static, etc.

def generate_field_value(field_name: str, field_config: str, schema: dict[str, any]) -> any:
    """Generate a value for a specific field based on its configuration."""
    
    if field_config == "iso8601":
        return faker.iso8601()
    
    elif field_config == "uuid":
        return f"req_{faker.uuid4()}"
    
    elif field_config == "weighted_choice":
        if field_name == "level":
            return random.choices(schema["log_levels"], weights=schema["log_level_weights"])[0]
        elif field_name == "error_type":
            return random.choices(schema["error_types"], weights=schema["error_type_weights"])[0]
    
    elif field_config.startswith("static:"):
        value = field_config.split(":", 1)[1]
        if value == "null":
            return None
        elif value.isdigit():
            return int(value)
        return value
    
    elif field_config.startswith("choice:"):
        pool_name = field_config.split(":", 1)[1]
        return random.choice(schema[pool_name])
    
    elif field_config.startswith("conditional:"):
        # For now, return placeholder - will be filled in second pass
        return None
    
    elif field_config.startswith("domain_specific:"):
        # For now, return placeholder - will be filled in second pass
        return None
    
    else:
        raise ValueError(f"Unknown field config: {field_config}")

# ============================================================================
# CONDITIONAL FIELD GENERATION
# ============================================================================
# Handles the second pass: generating fields that depend on other field values
# Uses the field type registry to dispatch to appropriate resolver functions

def generate_conditional_field(field_name: str, field_config: str, schema: dict[str, any], log_entry: dict[str, any]) -> any:
    """Generate a field value based on another field's value (like log level)."""
    
    condition_field = field_config.split(":", 1)[1]
    condition_value = log_entry.get(condition_field)
    
    # Use the field type registry to find the appropriate resolver
    resolver_name = f"resolve_{field_name}"
    if resolver_name in FIELD_GENERATORS:
        return FIELD_GENERATORS[resolver_name](condition_value, schema, log_entry)
    
    raise ValueError(f"No resolver found for conditional field: {field_name}")

# ============================================================================
# FIELD RESOLVER FUNCTIONS
# ============================================================================
# These functions handle specific field types and are automatically registered
# in the FIELD_GENERATORS registry. Each resolver knows how to generate a
# specific field based on the log level and other context.

@register_field_generator("resolve_status_code")
def resolve_status_code(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> int:
    """Resolve status code based on log level."""
    if level not in schema["status_codes"]:
        raise ValueError(f"Log level '{level}' not found in status_codes mapping")
    return random.choice(schema["status_codes"][level])

@register_field_generator("resolve_response_time_ms")
def resolve_response_time_ms(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> int:
    """Resolve response time based on log level."""
    if level not in schema["response_time_ranges"]:
        raise ValueError(f"Log level '{level}' not found in response_time_ranges mapping")
    time_range = schema["response_time_ranges"][level]
    return random.randint(time_range[0], time_range[1])

@register_field_generator("resolve_rate_limit_remaining")
def resolve_rate_limit_remaining(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> int:
    """Resolve rate limit remaining based on log level."""
    if level not in schema["rate_limit_ranges"]:
        raise ValueError(f"Log level '{level}' not found in rate_limit_ranges mapping")
    rate_range = schema["rate_limit_ranges"][level]
    return random.randint(rate_range[0], rate_range[1])

@register_field_generator("resolve_rate_limit_reset")
def resolve_rate_limit_reset(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> str:
    """Resolve rate limit reset timestamp."""
    return faker.future_datetime().isoformat()

@register_field_generator("resolve_response_body")
def resolve_response_body(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> str:
    """Resolve response body based on log level."""
    if is_success_level(level):
        return None
    else:
        error_message = generate_error_message(log_entry.get("error_type", "unknown"), schema)
        return f'{{"errors": {{"base": ["{error_message}"]}}}}'

@register_field_generator("resolve_error_type")
def resolve_error_type(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> str:
    """Resolve error type based on log level."""
    if is_success_level(level):
        return "success"
    else:
        # Filter out "success" from error types
        error_options = [opt for opt in schema["error_types"] if opt != "success"]
        error_weights = [schema["error_type_weights"][i] for i, opt in enumerate(schema["error_types"]) if opt != "success"]
        return random.choices(error_options, weights=error_weights)[0]

@register_field_generator("resolve_error_message")
def resolve_error_message(level: str, schema: dict[str, any], log_entry: dict[str, any]) -> str:
    """Resolve error message based on log level."""
    if is_success_level(level):
        return None
    else:
        return generate_error_message(log_entry.get("error_type", "unknown"), schema)

# ============================================================================
# DOMAIN-SPECIFIC FIELD GENERATION
# ============================================================================
# Handles fields that are specific to certain domains (e.g., Shopify request bodies)
# These fields often depend on the current log entry context and domain knowledge

def generate_domain_specific_field(field_name: str, field_config: str, schema: dict[str, any], log_entry: dict[str, any]) -> any:
    """Generate a domain-specific field like request body."""
    
    specific_type = field_config.split(":", 1)[1]
    
    if specific_type == "request_body":
        # Get the current endpoint and error type to choose appropriate template
        endpoint = log_entry.get("endpoint", schema["endpoints"][0])
        error_type = log_entry.get("error_type", "success")
        
        if endpoint in schema["request_body_templates"]:
            if error_type in schema["request_body_templates"][endpoint]:
                template = schema["request_body_templates"][endpoint][error_type]
                return template  # For now, return the template as-is
            else:
                # Fallback to success template
                return schema["request_body_templates"][endpoint].get("success", "{}")
        else:
            # Fallback for unknown endpoints
            return "{}"
    
    raise ValueError(f"Unknown domain-specific type: {specific_type}")

# ============================================================================
# ERROR MESSAGE GENERATION
# ============================================================================
# Generates realistic error messages based on error types and templates
# Supports simple template variable replacement for dynamic content

def generate_error_message(error_type: str, schema: dict[str, any]) -> str:
    """Generate an error message based on the error type."""
    
    if error_type == "success":
        return None
    
    template = schema["error_messages"].get(error_type, "Unknown error occurred")
    
    # Simple template variable replacement
    if "{{field}}" in template:
        fields = ["title", "email", "price", "quantity", "vendor"]
        template = template.replace("{{field}}", random.choice(fields))
    
    if "{{reset_time}}" in template:
        template = template.replace("{{reset_time}}", str(random.randint(30, 300)))
    
    if "{{resource_type}}" in template:
        resource_types = ["product", "order", "customer", "inventory"]
        template = template.replace("{{resource_type}}", random.choice(resource_types))
    
    if "{{resource_id}}" in template:
        template = template.replace("{{resource_id}}", str(random.randint(1000, 9999)))
    
    return template

# ============================================================================
# MAIN EXECUTION
# ============================================================================
# Entry point when running the script directly
# Generates a single log entry for testing purposes

if __name__ == "__main__":
    # Generate a single log entry for testing
    try:
        log_entry = generate_log_entry("shopify")
        print("Generated log entry:")
        print(yaml.dump(log_entry, default_flow_style=False, sort_keys=False))
    except Exception as e:
        print(f"Error generating log entry: {e}")
        exit(1) 