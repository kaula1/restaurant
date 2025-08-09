"""
Validation utilities for the Restaurant Table Ordering System.
"""

import re
from typing import Optional, List, Dict, Any
from decimal import Decimal, InvalidOperation
from email_validator import validate_email as email_validate, EmailNotValidError


def validate_email(email: str) -> Dict[str, Any]:
    """Validate email address."""
    try:
        # Validate and get normalized result
        valid = email_validate(email)
        return {
            "is_valid": True,
            "normalized": valid.email,
            "local": valid.local,
            "domain": valid.domain
        }
    except EmailNotValidError as e:
        return {
            "is_valid": False,
            "error": str(e)
        }


def validate_phone(phone: str, country_code: str = "US") -> Dict[str, Any]:
    """Validate phone number."""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Basic validation for US phone numbers
    if country_code == "US":
        if len(digits_only) == 10:
            # Format: (XXX) XXX-XXXX
            formatted = f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
            return {
                "is_valid": True,
                "formatted": formatted,
                "digits_only": digits_only
            }
        elif len(digits_only) == 11 and digits_only.startswith('1'):
            # Format: +1 (XXX) XXX-XXXX
            formatted = f"+1 ({digits_only[1:4]}) {digits_only[4:7]}-{digits_only[7:]}"
            return {
                "is_valid": True,
                "formatted": formatted,
                "digits_only": digits_only
            }
    
    return {
        "is_valid": False,
        "error": "Invalid phone number format"
    }


def validate_price(price: Any) -> Dict[str, Any]:
    """Validate price value."""
    try:
        if isinstance(price, str):
            # Remove currency symbols and whitespace
            price_str = re.sub(r'[$,\s]', '', price)
            decimal_price = Decimal(price_str)
        elif isinstance(price, (int, float)):
            decimal_price = Decimal(str(price))
        elif isinstance(price, Decimal):
            decimal_price = price
        else:
            return {
                "is_valid": False,
                "error": "Price must be a number or string"
            }
        
        # Check if price is positive
        if decimal_price < 0:
            return {
                "is_valid": False,
                "error": "Price must be positive"
            }
        
        # Check if price has reasonable precision (max 2 decimal places)
        if decimal_price.as_tuple().exponent < -2:
            return {
                "is_valid": False,
                "error": "Price cannot have more than 2 decimal places"
            }
        
        # Check if price is within reasonable range
        if decimal_price > Decimal('9999.99'):
            return {
                "is_valid": False,
                "error": "Price cannot exceed $9,999.99"
            }
        
        return {
            "is_valid": True,
            "decimal": decimal_price,
            "float": float(decimal_price),
            "formatted": f"${decimal_price:.2f}"
        }
        
    except (InvalidOperation, ValueError) as e:
        return {
            "is_valid": False,
            "error": f"Invalid price format: {str(e)}"
        }


def validate_table_number(table_number: Any) -> Dict[str, Any]:
    """Validate table number."""
    try:
        if isinstance(table_number, str):
            num = int(table_number)
        elif isinstance(table_number, int):
            num = table_number
        else:
            return {
                "is_valid": False,
                "error": "Table number must be an integer"
            }
        
        if num < 1:
            return {
                "is_valid": False,
                "error": "Table number must be positive"
            }
        
        if num > 999:
            return {
                "is_valid": False,
                "error": "Table number cannot exceed 999"
            }
        
        return {
            "is_valid": True,
            "number": num
        }
        
    except ValueError:
        return {
            "is_valid": False,
            "error": "Invalid table number format"
        }


def validate_quantity(quantity: Any) -> Dict[str, Any]:
    """Validate quantity value."""
    try:
        if isinstance(quantity, str):
            num = int(quantity)
        elif isinstance(quantity, int):
            num = quantity
        else:
            return {
                "is_valid": False,
                "error": "Quantity must be an integer"
            }
        
        if num < 1:
            return {
                "is_valid": False,
                "error": "Quantity must be positive"
            }
        
        if num > 100:
            return {
                "is_valid": False,
                "error": "Quantity cannot exceed 100"
            }
        
        return {
            "is_valid": True,
            "quantity": num
        }
        
    except ValueError:
        return {
            "is_valid": False,
            "error": "Invalid quantity format"
        }


def validate_order_status(status: str) -> Dict[str, Any]:
    """Validate order status."""
    valid_statuses = {
        "pending", "received", "in_kitchen", "ready", "served", "cancelled"
    }
    
    if status.lower() in valid_statuses:
        return {
            "is_valid": True,
            "status": status.lower()
        }
    
    return {
        "is_valid": False,
        "error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
    }


def validate_user_role(role: str) -> Dict[str, Any]:
    """Validate user role."""
    valid_roles = {"admin", "waiter", "kitchen"}
    
    if role.lower() in valid_roles:
        return {
            "is_valid": True,
            "role": role.lower()
        }
    
    return {
        "is_valid": False,
        "error": f"Invalid role. Must be one of: {', '.join(valid_roles)}"
    }


def validate_menu_item_name(name: str) -> Dict[str, Any]:
    """Validate menu item name."""
    if not name or not name.strip():
        return {
            "is_valid": False,
            "error": "Menu item name cannot be empty"
        }
    
    name = name.strip()
    
    if len(name) < 2:
        return {
            "is_valid": False,
            "error": "Menu item name must be at least 2 characters"
        }
    
    if len(name) > 200:
        return {
            "is_valid": False,
            "error": "Menu item name cannot exceed 200 characters"
        }
    
    # Check for valid characters (letters, numbers, spaces, common punctuation)
    if not re.match(r'^[a-zA-Z0-9\s\-\'\&\.\,\(\)]+$', name):
        return {
            "is_valid": False,
            "error": "Menu item name contains invalid characters"
        }
    
    return {
        "is_valid": True,
        "name": name
    }


def validate_special_instructions(instructions: Optional[str]) -> Dict[str, Any]:
    """Validate special instructions."""
    if not instructions:
        return {
            "is_valid": True,
            "instructions": None
        }
    
    instructions = instructions.strip()
    
    if len(instructions) > 500:
        return {
            "is_valid": False,
            "error": "Special instructions cannot exceed 500 characters"
        }
    
    # Check for potentially harmful content
    harmful_patterns = [
        r'<script',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe',
        r'<object',
        r'<embed'
    ]
    
    for pattern in harmful_patterns:
        if re.search(pattern, instructions, re.IGNORECASE):
            return {
                "is_valid": False,
                "error": "Special instructions contain invalid content"
            }
    
    return {
        "is_valid": True,
        "instructions": instructions
    }


def validate_allergens(allergens: Optional[List[str]]) -> Dict[str, Any]:
    """Validate allergens list."""
    if not allergens:
        return {
            "is_valid": True,
            "allergens": []
        }
    
    if not isinstance(allergens, list):
        return {
            "is_valid": False,
            "error": "Allergens must be a list"
        }
    
    valid_allergens = {
        "dairy", "eggs", "fish", "shellfish", "tree nuts", "peanuts",
        "wheat", "gluten", "soy", "sesame", "sulfites", "mustard"
    }
    
    cleaned_allergens = []
    for allergen in allergens:
        if not isinstance(allergen, str):
            return {
                "is_valid": False,
                "error": "Each allergen must be a string"
            }
        
        allergen = allergen.lower().strip()
        if allergen not in valid_allergens:
            return {
                "is_valid": False,
                "error": f"Invalid allergen: {allergen}. Valid allergens: {', '.join(valid_allergens)}"
            }
        
        if allergen not in cleaned_allergens:
            cleaned_allergens.append(allergen)
    
    return {
        "is_valid": True,
        "allergens": cleaned_allergens
    }


def validate_dietary_info(dietary_info: Optional[List[str]]) -> Dict[str, Any]:
    """Validate dietary information list."""
    if not dietary_info:
        return {
            "is_valid": True,
            "dietary_info": []
        }
    
    if not isinstance(dietary_info, list):
        return {
            "is_valid": False,
            "error": "Dietary info must be a list"
        }
    
    valid_dietary_info = {
        "vegetarian", "vegan", "gluten-free", "dairy-free", "nut-free",
        "low-sodium", "low-fat", "keto", "paleo", "halal", "kosher"
    }
    
    cleaned_info = []
    for info in dietary_info:
        if not isinstance(info, str):
            return {
                "is_valid": False,
                "error": "Each dietary info item must be a string"
            }
        
        info = info.lower().strip()
        if info not in valid_dietary_info:
            return {
                "is_valid": False,
                "error": f"Invalid dietary info: {info}. Valid options: {', '.join(valid_dietary_info)}"
            }
        
        if info not in cleaned_info:
            cleaned_info.append(info)
    
    return {
        "is_valid": True,
        "dietary_info": cleaned_info
    }


def validate_image_url(url: Optional[str]) -> Dict[str, Any]:
    """Validate image URL."""
    if not url:
        return {
            "is_valid": True,
            "url": None
        }
    
    url = url.strip()
    
    # Basic URL validation
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    if not url_pattern.match(url):
        return {
            "is_valid": False,
            "error": "Invalid URL format"
        }
    
    # Check for image file extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'}
    url_lower = url.lower()
    
    if not any(url_lower.endswith(ext) for ext in image_extensions):
        # Allow URLs without extensions (might be dynamic image URLs)
        pass
    
    return {
        "is_valid": True,
        "url": url
    }


def validate_preparation_time(time_minutes: Any) -> Dict[str, Any]:
    """Validate preparation time in minutes."""
    try:
        if isinstance(time_minutes, str):
            minutes = int(time_minutes)
        elif isinstance(time_minutes, int):
            minutes = time_minutes
        else:
            return {
                "is_valid": False,
                "error": "Preparation time must be an integer"
            }
        
        if minutes < 1:
            return {
                "is_valid": False,
                "error": "Preparation time must be at least 1 minute"
            }
        
        if minutes > 180:  # 3 hours
            return {
                "is_valid": False,
                "error": "Preparation time cannot exceed 180 minutes"
            }
        
        return {
            "is_valid": True,
            "minutes": minutes
        }
        
    except ValueError:
        return {
            "is_valid": False,
            "error": "Invalid preparation time format"
        }

