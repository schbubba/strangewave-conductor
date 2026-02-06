import yaml
from pluralizer import Pluralizer
import pyperclip

pluralizer = Pluralizer()

def snake_to_title(snake_str):
    # Clean up invalid characters first
    cleaned = snake_str.strip().lstrip('-').replace("-", "_")
    return cleaned.replace("_", " ").title().replace(" ", "")

def sanitize_property_name(name):
    """Ensure property name is a valid Python identifier"""
    # Remove leading hyphens and invalid characters
    sanitized = name.strip().lstrip('-').replace("-", "_")
    
    # If it starts with a number, prefix with underscore
    if sanitized and sanitized[0].isdigit():
        sanitized = "_" + sanitized
    
    # Replace any remaining invalid characters
    sanitized = "".join(c if c.isalnum() or c == "_" else "_" for c in sanitized)
    
    return sanitized if sanitized else "unknown"

def is_list(value) -> bool:
    return isinstance(value, list)

def is_scalar(value) -> bool:
    return isinstance(value, (str, int, float, bool, type(None)))

def get_python_type(value):
    """Convert Python value to type annotation string"""
    if isinstance(value, bool):
        return "bool"
    elif isinstance(value, int):
        return "int"
    elif isinstance(value, float):
        return "float"
    elif isinstance(value, str):
        return "str"
    elif value is None:
        return "Any"
    else:
        return "Any"

class_names = {}

def get_class_names(name: str, obj_dict: dict, path=""):
    """
    Recursively process dictionary structures to identify and register classes.
    Returns the class name for this structure.
    """
    if not isinstance(obj_dict, dict):
        return None
    
    # Singularize and create class name
    class_name = snake_to_title(pluralizer.singular(name))
    
    print(f"Processing: {path}/{class_name}" if path else class_name)
    
    # Initialize properties list for this class if not exists
    # We'll allow overwriting to catch all properties from multiple instances
    class_properties = []
    
    for key, value in obj_dict.items():
        # Sanitize the property name
        sanitized_key = sanitize_property_name(key)
        
        property_info = {
            "name": sanitized_key,
            "original_name": key,  # Store original for config.get()
            "is_list": False,
            "is_scalar": False,
            "is_complex": False,
            "type": "Any",
            "optional": value is None
        }
        
        if is_list(value):
            property_info["is_list"] = True
            
            if len(value) == 0:
                # Empty list - default to Any
                property_info["type"] = "list[Any]"
            elif is_scalar(value[0]):
                # List of scalars
                item_type = get_python_type(value[0])
                property_info["type"] = f"list[{item_type}]"
            else:
                # List of complex objects (dicts)
                # Use the property name (singularized) as the item class name
                item_class_name = snake_to_title(pluralizer.singular(key))
                property_info["type"] = f"list[{item_class_name}]"
                
                # Process ALL dict items to ensure we capture all nested classes
                for item in value:
                    if isinstance(item, dict):
                        # Check if this dict has a single key that wraps the actual structure
                        if len(item) == 1:
                            wrapper_key = list(item.keys())[0]
                            actual_dict = item[wrapper_key]
                            if isinstance(actual_dict, dict):
                                # Use the wrapper key as the class name instead
                                item_class_name = snake_to_title(pluralizer.singular(wrapper_key))
                                property_info["type"] = f"list[{item_class_name}]"
                                property_info["wrapper_key"] = wrapper_key
                                # Process this nested structure
                                get_class_names(wrapper_key, actual_dict, path=class_name)
                            else:
                                get_class_names(key, item, path=class_name)
                        else:
                            # Process the item directly
                            get_class_names(key, item, path=class_name)
        
        elif is_scalar(value):
            property_info["is_scalar"] = True
            property_info["type"] = get_python_type(value)
        
        else:
            # Complex object (dict)
            property_info["is_complex"] = True
            nested_class_name = snake_to_title(key)
            property_info["type"] = nested_class_name
            
            # Recursively process nested object
            get_class_names(key, value, path=class_name)
        
        class_properties.append(property_info)
    
    # Merge properties if class already exists, otherwise create new
    if class_name in class_names:
        # Merge properties - add any new ones not already present
        existing_prop_names = {p["name"] for p in class_names[class_name]}
        for prop in class_properties:
            if prop["name"] not in existing_prop_names:
                class_names[class_name].append(prop)
    else:
        class_names[class_name] = class_properties
    
    return class_name

def topological_sort_classes():
    """
    Sort classes so that dependencies are defined before the classes that use them.
    Returns a list of class names in the correct order.
    """
    # Build dependency graph (who depends on whom)
    dependencies = {}
    for class_name, properties in class_names.items():
        deps = set()
        for prop in properties:
            prop_type = prop["type"]
            
            # Extract type from list[Type] or Type | None
            if prop_type.startswith("list["):
                inner_type = prop_type[5:-1]
                if inner_type in class_names:
                    deps.add(inner_type)
            elif " | " in prop_type:
                # Handle Optional types
                base_type = prop_type.split(" | ")[0]
                if base_type in class_names:
                    deps.add(base_type)
            elif prop_type in class_names:
                deps.add(prop_type)
        
        dependencies[class_name] = deps
    
    # Topological sort using DFS
    sorted_classes = []
    visited = set()
    visiting = set()
    
    def visit(cls):
        if cls in visited:
            return
        if cls in visiting:
            print(f"Warning: Circular dependency detected involving {cls}")
            return
        
        visiting.add(cls)
        
        # Visit all dependencies first
        for dep in dependencies.get(cls, set()):
            visit(dep)
        
        visiting.remove(cls)
        visited.add(cls)
        sorted_classes.append(cls)
    
    # Visit all classes
    for cls in sorted(class_names.keys()):
        visit(cls)
    
    return sorted_classes

# Generate class strings
def generate_class_strings():
    class_strings = ["from api_dto import api_dto, BaseDTO\n", "from typing import Any\n\n"]
    
    # Sort classes topologically so dependencies come first
    sorted_class_names = topological_sort_classes()
    
    for class_name in sorted_class_names:
        properties = class_names[class_name]
        class_string = "@api_dto\n"
        class_string += f"class {class_name}(BaseDTO):\n"
        
        if not properties:
            class_string += "    pass\n"
        else:
            for prop in properties:
                name = prop["name"]
                original_name = prop.get("original_name", name)
                prop_type = prop["type"]
                
                # Handle optional types
                if prop["optional"] and prop_type != "None":
                    prop_type = f"{prop_type} | None"
                
                class_string += f"    {name}: {prop_type}\n"
            class_string += f"\n"
            class_string += f"    @classmethod\n"
            class_string += f"    def load_config(cls, config: dict):\n"
            class_string += f"        if not config: return None\n"
            class_string += f"\n"
            class_string += f"        obj = cls()\n"
            
            for prop in properties:
                name = prop["name"]
                original_name = prop.get("original_name", name)
                prop_type: str = prop["type"]
                
                # Handle lists of complex objects
                if prop_type.startswith("list[") and not prop["is_scalar"]:
                    # Extract the class name from list[ClassName]
                    inner_type = prop_type[5:-1]  # Remove "list[" and "]"
                    
                    # Check if it's a complex type (not a primitive)
                    if inner_type in class_names.keys():
                        singular_name = pluralizer.singular(original_name)
                        wrapper_key = prop.get("wrapper_key", singular_name)
                        
                        class_string += f"\n        # Process {name} list\n"
                        class_string += f"        obj.{name} = []\n"
                        class_string += f"        {name}_list = config.get('{original_name}', [])\n"
                        class_string += f"        if {name}_list:\n"
                        class_string += f"            for {singular_name}_wrapper in {name}_list:\n"
                        class_string += f"                # Unwrap '{wrapper_key}:' key if it exists\n"
                        class_string += f"                {singular_name}_data = {singular_name}_wrapper.get('{wrapper_key}', {singular_name}_wrapper) if isinstance({singular_name}_wrapper, dict) else {singular_name}_wrapper\n"
                        class_string += f"                obj.{name}.append({inner_type}.load_config({singular_name}_data))\n"
                    else:
                        # List of primitives
                        class_string += f"        obj.{name} = config.get('{original_name}', [])\n"
                
                # Handle complex objects (not lists)
                elif prop["is_complex"] and prop_type in class_names.keys():
                    class_string += f"\n        # Instantiate {prop_type} object\n"
                    class_string += f"        {name}_data = config.get('{original_name}')\n"
                    class_string += f"        obj.{name} = {prop_type}.load_config({name}_data) if {name}_data else None\n"
                
                # Handle scalars
                else:
                    default_value = "[]" if prop_type.startswith("list[") else "None" if prop["optional"] else ""
                    if default_value:
                        class_string += f"        obj.{name} = config.get('{original_name}', {default_value})\n"
                    else:
                        class_string += f"        obj.{name} = config.get('{original_name}')\n"

            class_string += f"\n        return obj\n\n"

        class_strings.append(class_string)
    return class_strings


def process_configs(config_directory):
    import pathlib

    path = pathlib.Path(config_directory)
    files = [f for f in path.iterdir() if f.is_file() and f.name.lower().endswith(".yaml")]

    files.sort()

    for f in files:
        print(f"\n=== Processing file: {f.name} ===")
        with open(f, 'r', encoding="utf-8") as file:
            config_data = file.read()
        config = yaml.safe_load(config_data)
        get_class_names("DeviceConfig", config)

path = "./configs/"

process_configs(path)

print(f"\n=== Generated {len(class_names)} classes ===")
print(f"Classes: {', '.join(sorted(class_names.keys()))}")

class_strings = generate_class_strings()
class_string = "".join(class_strings)
pyperclip.copy(class_string)

print("\n=== DTO classes copied to clipboard! ===")