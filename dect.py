import sys
import importlib
from types import ModuleType

def explore_submodule(submodule_full_name, depth=0):
    """Recursively explore a submodule and its contents - SHOW EVERYTHING"""
    indent = "    " * depth
    
    try:
        # Handle submodules like 'sys.monitoring' by accessing through parent
        if '.' in submodule_full_name:
            parent_name, child_name = submodule_full_name.rsplit('.', 1)
            parent_module = __import__(parent_name)
            submodule = getattr(parent_module, child_name)
        else:
            submodule = __import__(submodule_full_name)
        
        print(f"{indent}📁 {submodule_full_name}")
        
        methods = []
        attributes = []
        sub_submodules = []
        
        for attr_name in dir(submodule):
            if attr_name.startswith("__"):
                continue
                
            try:
                attr_value = getattr(submodule, attr_name)
                full_name = f"{submodule_full_name}.{attr_name}"
                
                if callable(attr_value):
                    methods.append(attr_name)
                elif isinstance(attr_value, ModuleType) and attr_value.__name__ != submodule_full_name:
                    sub_submodules.append(full_name)
                else:
                    attributes.append(attr_name)
                    
            except (AttributeError, Exception):
                continue
        
        # Show ALL methods - NO TRUNCATION
        if methods:
            print(f"{indent}  METHODS ({len(methods)}):")
            for method in sorted(methods):
                print(f"{indent}    ⚡ {method}")
        
        # Show ALL attributes - NO TRUNCATION
        if attributes:
            print(f"{indent}  ATTRIBUTES ({len(attributes)}):")
            for attr in sorted(attributes):
                try:
                    attr_value = getattr(submodule, attr)
                    print(f"{indent}    📝 {attr} = {repr(attr_value)}")
                except:
                    print(f"{indent}    📝 {attr} = <cannot access>")
        
        # Recursively explore ALL sub-submodules
        if sub_submodules:
            print(f"{indent}  SUB-SUBMODULES ({len(sub_submodules)}):")
            for sub_submod in sorted(sub_submodules):
                explore_submodule(sub_submod, depth + 1)
                
    except (ImportError, AttributeError, Exception) as e:
        print(f"{indent}❌ Cannot explore {submodule_full_name}: {e}")

def get_complete_module_structure():
    """Get complete structure of all built-in modules"""
    modules_list = list(sys.builtin_module_names)
    complete_structure = {}
    
    for module_name in modules_list:
        try:
            module = __import__(module_name)
            module_structure = {
                'methods': [],
                'attributes': [],
                'submodules': []
            }
            
            # Get ALL attributes
            for attr_name in dir(module):
                if attr_name.startswith("__"):
                    continue
                    
                try:
                    attr_value = getattr(module, attr_name)
                    
                    # METHOD (callable)
                    if callable(attr_value):
                        module_structure['methods'].append(attr_name)
                    
                    # SUBMODULE
                    elif isinstance(attr_value, ModuleType) and attr_value.__name__ != module_name:
                        module_structure['submodules'].append(f"{module_name}.{attr_name}")
                    
                    # ATTRIBUTE (non-callable, non-module)
                    else:
                        module_structure['attributes'].append(attr_name)
                        
                except (AttributeError, Exception):
                    continue
            
            # Sort all lists
            module_structure['methods'] = sorted(module_structure['methods'])
            module_structure['attributes'] = sorted(module_structure['attributes'])
            module_structure['submodules'] = sorted(module_structure['submodules'])
            
            complete_structure[module_name] = module_structure
            
        except ImportError:
            continue
    
    return complete_structure

def print_module_summary(module_name, data):
    """Print COMPLETE summary for a single module - SHOW EVERYTHING"""
    print(f"\n📦 {module_name}")
    print("=" * 60)
    
    # Show ALL METHODS - NO TRUNCATION
    if data['methods']:
        print(f"⚡ METHODS ({len(data['methods'])}):")
        for method in data['methods']:
            print(f"   {method}")
    else:
        print(f"⚡ METHODS: 0")
    
    # Show ALL ATTRIBUTES - NO TRUNCATION
    if data['attributes']:
        print(f"\n📝 ATTRIBUTES ({len(data['attributes'])}):")
        for attr in data['attributes']:
            try:
                module = __import__(module_name)
                attr_value = getattr(module, attr)
                print(f"   {attr} = {repr(attr_value)}")
            except:
                print(f"   {attr} = <cannot access>")
    else:
        print(f"\n📝 ATTRIBUTES: 0")
    
    # Show ALL SUBMODULES with recursive exploration - NO TRUNCATION
    if data['submodules']:
        print(f"\n📁 SUBMODULES ({len(data['submodules'])}):")
        for submod in data['submodules']:
            explore_submodule(submod, depth=1)
    else:
        print(f"\n📁 SUBMODULES: 0")

# Main execution
def main():
    print("🐍 COMPLETE PYTHON MODULE ANALYSIS - SHOWING EVERYTHING")
    print("=" * 70)
    
    # Get complete structure
    print("🔍 Scanning all built-in modules...")
    structure = get_complete_module_structure()
    
    # Print complete details for each module
    for module_name, data in structure.items():
        print_module_summary(module_name, data)
    
    # Print overall statistics
    print(f"\n📊 OVERALL SUMMARY")
    print("=" * 50)
    total_modules = len(structure)
    total_methods = sum(len(data['methods']) for data in structure.values())
    total_attributes = sum(len(data['attributes']) for data in structure.values())
    total_submodules = sum(len(data['submodules']) for data in structure.values())
    
    print(f"📦 Total Modules Analyzed: {total_modules}")
    print(f"⚡ Total Methods: {total_methods}")
    print(f"📝 Total Attributes: {total_attributes}")
    print(f"📁 Total Submodules: {total_submodules}")

# Alternative: Save to file if output is too large
def save_complete_analysis_to_file(filename="python_modules_complete_analysis.txt"):
    """Save complete analysis to file to avoid terminal overflow"""
    import sys
    from types import ModuleType
    
    original_stdout = sys.stdout
    
    with open(filename, 'w', encoding='utf-8') as f:
        sys.stdout = f
        
        print("🐍 COMPLETE PYTHON MODULE ANALYSIS - SHOWING EVERYTHING")
        print("=" * 70)
        
        modules_list = list(sys.builtin_module_names)
        
        for module_name in modules_list:
            try:
                module = __import__(module_name)
                print(f"\n📦 {module_name}")
                print("=" * 60)
                
                # Methods
                methods = []
                for attr_name in dir(module):
                    if not attr_name.startswith("__"):
                        try:
                            attr_value = getattr(module, attr_name)
                            if callable(attr_value):
                                methods.append(attr_name)
                        except:
                            pass
                
                print(f"⚡ METHODS ({len(methods)}):")
                for method in sorted(methods):
                    print(f"   {method}")
                
                # Attributes
                attributes = []
                for attr_name in dir(module):
                    if not attr_name.startswith("__"):
                        try:
                            attr_value = getattr(module, attr_name)
                            if not callable(attr_value) and not isinstance(attr_value, ModuleType):
                                attributes.append(attr_name)
                        except:
                            pass
                
                print(f"\n📝 ATTRIBUTES ({len(attributes)}):")
                for attr in sorted(attributes):
                    try:
                        attr_value = getattr(module, attr)
                        print(f"   {attr} = {repr(attr_value)}")
                    except:
                        print(f"   {attr} = <cannot access>")
                
                # Submodules
                submodules = []
                for attr_name in dir(module):
                    if not attr_name.startswith("__"):
                        try:
                            attr_value = getattr(module, attr_name)
                            if isinstance(attr_value, ModuleType) and attr_value.__name__ != module_name:
                                submodules.append(attr_name)
                        except:
                            pass
                
                print(f"\n📁 SUBMODULES ({len(submodules)}):")
                for submod in sorted(submodules):
                    print(f"   {module_name}.{submod}")
                
            except ImportError:
                print(f"\n❌ {module_name} - Cannot import")
        
        sys.stdout = original_stdout
    
    print(f"✅ Complete analysis saved to: {filename}")

if __name__ == "__main__":
    # Choose one of these options:
    
    # Option 1: Show everything in terminal (might be overwhelming)
    main()
    
    # Option 2: Save to file (recommended for large output)
    # save_complete_analysis_to_file()