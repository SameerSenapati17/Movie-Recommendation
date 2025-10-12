import json
import sys

# Read the notebook
with open('notebook86c26b4f17.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

print("Analyzing notebook...")
print(f"Total cells: {len(notebook['cells'])}")

issues_found = []
fixes_applied = []

# Check each cell for common issues
for idx, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        
        # Check for deprecated pandas methods
        if 'movies.isnull()' in source:
            issues_found.append(f"Cell {idx}: Uses deprecated .isnull() method")
        
        # Check for file path issues
        if '/kaggle/input' in source:
            issues_found.append(f"Cell {idx}: Contains Kaggle-specific paths")
        
        # Check for missing imports
        if 'ast.literal_eval' in source and 'import ast' not in source:
            # Check if ast was imported in previous cells
            ast_imported = False
            for prev_idx in range(idx):
                prev_source = ''.join(notebook['cells'][prev_idx]['source'])
                if 'import ast' in prev_source:
                    ast_imported = True
                    break
            if not ast_imported:
                issues_found.append(f"Cell {idx}: Uses ast.literal_eval without import")

print("\n=== ISSUES FOUND ===")
if issues_found:
    for issue in issues_found:
        print(f"  - {issue}")
else:
    print("  No issues found!")

print("\n=== SUMMARY ===")
print(f"Code cells: {sum(1 for c in notebook['cells'] if c['cell_type'] == 'code')}")
print(f"Markdown cells: {sum(1 for c in notebook['cells'] if c['cell_type'] == 'markdown')}")
print(f"Total issues: {len(issues_found)}")
