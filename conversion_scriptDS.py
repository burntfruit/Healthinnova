import xml.etree.ElementTree as ET
import json
from pathlib import Path


def load_mappings(mapper_file: str):
    """Parse mapper.xml and extract mapping rules."""
    tree = ET.parse(mapper_file)
    root = tree.getroot()

    mappings = []
    
    # DS 20/07/26 New code to handle Group element
    if root.find("group"):
        for group in root.findall("group"):
            pxsource = group.attrib['source']
            pxtarget = group.attrib['target']
            for mapper in group.findall("mapper"):
                source = pxsource + mapper.find("source").text.strip()
                target = pxtarget + mapper.find("target").text.strip()
                mappings.append((source, target))
                print(mappings)    
    else:   
        for mapper in root.findall("mapper"):
            source = mapper.find("source").text.strip()
            target = mapper.find("target").text.strip()
            mappings.append((source, target))
            print(mappings)
    return mappings


def generate_transformer(mappings, output_file="transformer.py"):
    """Generate a Python script based on mappings."""
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("import json\n")
        f.write("import xml.etree.ElementTree as ET\n\n")

        # DS 20/07/26 Commented out else statement, which was bypassing the for loop
        #f.write("        else:\n")
        #f.write("            return ''  # missing value\n")
        #f.write("    return data\n\n")
        
        #DS 20/07/26 New function to build xml with repeating data
        f.write("def build_xml(parent,data):\n")
        f.write("   if isinstance(data, dict):\n")
        f.write("       for key,value in data.items():\n")
        f.write("           match key:\n")
        for source, target in mappings:
            target_path = target.strip("/").split("/")
            element_name = target_path[-1]
            actual_source = source.rstrip("/").split("/")[-1]
            f.write(f"               case '{actual_source}':\n")
            f.write(f"                   child = ET.SubElement(parent, '{element_name}')\n")
            f.write("                   build_xml(child,value)\n")
        f.write("               case _:\n")
        f.write("                   if isinstance(value, (dict, list)):\n")
        f.write("                       build_xml(parent, value)\n")
        f.write("\n")
        f.write("   elif isinstance(data, list):\n")
        f.write("       for item in data:\n")
        f.write("           build_xml(parent, item)\n")
        f.write("\n")
        f.write("   else:\n")
        f.write("       parent.text = str(data)\n")
        f.write("\n")
            
        f.write("def transform(json_input):\n")
        f.write("   data = json.loads(json_input)\n")
        # get root element name from first mapping
        root_element = mappings[0][1].strip("/").split("/")[0]
        f.write(f"   root = ET.Element('{root_element}')\n")
        f.write("   build_xml(root,data)\n")
        f.write("   return ET.tostring(root, encoding='unicode')\n\n")

        f.write("if __name__ == '__main__':\n")
        f.write("    import sys\n")
        f.write("    json_file = sys.argv[1]\n")
        f.write("    with open(json_file, 'r', encoding='utf-8') as jf:\n")
        f.write("        json_input = jf.read()\n")
        f.write("    output_xml = transform(json_input)\n")
        f.write("    print(output_xml)\n")


if __name__ == "__main__":
    # DS 20/07/26 Allowing input of an xml file, keeping the code dynamic
    import sys
    xml_file = sys.argv[1]
    with open(xml_file, 'r', encoding='utf-8') as xm:
        mappings = load_mappings(xm)
    generate_transformer(mappings, "transformer.py")
    print("✅ Generated transformer.py based on " + xml_file)
