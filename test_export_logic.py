import re
import json

def process_export_tags_logic(content: str):
    """Refined logic for process_export_tags."""
    if '<EXPORT_DATA' not in content.upper():
        return content
        
    # Case-insensitive tag matching
    tag_pattern = re.compile(r'<(EXPORT_DATA)\s*([^>]*)>(.*?)</\1>', re.DOTALL | re.IGNORECASE)
    replacements = []
    
    for match in tag_pattern.finditer(content):
        attrs_str = match.group(2)
        json_content = match.group(3)
        
        def get_attr(s, name):
            # Handle spaces around =
            m = re.search(fr'{name}\s*=\s*["\']([^"\']*)["\']', s, re.IGNORECASE)
            return m.group(1) if m else None

        fmt = get_attr(attrs_str, "format") or "excel"
        filename = get_attr(attrs_str, "filename") or "export"
        
        try:
            # Better JSON extraction: find first { and last }
            start_idx = json_content.find('{')
            end_idx = json_content.rfind('}')
            if start_idx != -1 and end_idx != -1:
                cleaned_json = json_content[start_idx:end_idx+1]
            else:
                cleaned_json = json_content.strip()
                
            raw_data = json.loads(cleaned_json)
            # Simulating API call success
            download_url = f"http://localhost:8000/api/export/download/{filename}.{fmt}"
            
            link_html = f"[Download {filename}.{fmt}]({download_url})"
            replacements.append((match.start(), match.end(), f"\n{link_html}\n"))
            
        except Exception as e:
            replacements.append((match.start(), match.end(), f"\n\n🚨 **Export Error**: {str(e)}\n\n"))

    processed_content = content
    for start, end, text in sorted(replacements, key=lambda x: x[0], reverse=True):
        processed_content = processed_content[:start] + text + processed_content[end:]
        
    return processed_content

# Test Cases
print("Test 1: Normal tag")
content1 = '<EXPORT_DATA format="excel" filename="tests">{"columns":["A"],"data":[["B"]]}</EXPORT_DATA>'
print(process_export_tags_logic(content1))

print("\nTest 2: Case insensitive and spaces")
content2 = '<export_data format = "csv" filename = "data">{"columns":["1"],"data":[["2"]]}</export_data>'
print(process_export_tags_logic(content2))

print("\nTest 3: Markdown padding and extra text")
content3 = '<EXPORT_DATA format="pdf">Here is your PDF data:\n```json\n{"columns":["X"],"data":[["Y"]]}\n```\nEnjoy!</EXPORT_DATA>'
print(process_export_tags_logic(content3))

print("\nTest 4: Corrupted data (Doubled input simulation)")
# If chunk "{"col": "val"}" is doubled, it becomes "{"col": "val"}{"col": "val"}"
doubled_json = '{"columns":["A"],"data":[["B"]]}' * 2
content4 = f'<EXPORT_DATA format="json">{doubled_json}</EXPORT_DATA>'
print(process_export_tags_logic(content4))
