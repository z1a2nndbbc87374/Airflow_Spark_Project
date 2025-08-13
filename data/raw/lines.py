import json

input_path = './data/raw/imdb_top300_raw.json'
output_path = './data/raw/imdb_top300_raw_lines.json'

with open(input_path, 'r', encoding='utf-8') as f_in:
    data = json.load(f_in)  # Loads entire JSON array

with open(output_path, 'w', encoding='utf-8') as f_out:
    for item in data:
        f_out.write(json.dumps(item) + '\n')  # Write each object as one line
