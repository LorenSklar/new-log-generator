# Coding Style Rules & Preferences

## **CRITICAL: User's Coding Style Preferences**

### **NO CLASSES**
- **NEVER** create classes for applications
- The app itself is already encapsulation
- Use simple functions only
- Classes are truly unnecessary for this use case

### **NO TYPE LIBRARIES**
- **NEVER** import from `typing` library
- Use type hints only (e.g., `def function(param: str) -> dict:`)
- No `from typing import Dict, List, Iterator, Union`
- Python 3.11+ has built-in type hints

### **NO UNDERSCORE PREFIXES**
- **NEVER** use `_function_name` for "private" functions
- This is NOT standard Python
- Use simple function names: `function_name`
- No artificial privacy - just clear naming

### **ONE FILE AT A TIME**
- **NEVER** generate multiple files at once
- Build one file, get user feedback, then move to next
- User wants to understand and adjust each piece
- No overwhelming code dumps

### **SIMPLE, FUNCTION-BASED CODE**
- Keep it minimal and Pythonic
- Avoid overengineering
- Single-function solutions preferred
- No unnecessary complexity

## **Moving Forward**

- I will follow these rules exactly
- I will ask before writing any code
- I will ask for confirmation before deleting a file even if I think that is what you want
- I will build one file at a time
- I will respect your coding style preferences
- No more overengineering or ignoring your instructions 