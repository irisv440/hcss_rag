# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 11:01:04 2026

@author: irisv
"""

from pathlib import Path
from docx import Document



path = Path(__file__).parent.parent/"data"/"HCSS_short_sleep_definition_2026-10-30.docx"

doc = Document(path)

for i, paragraph in enumerate(doc.paragraphs):
    print(i, paragraph.style.name, "|", paragraph.text[:60])
    
    
chunks = []

chunk= []

for paragraph in doc.paragraphs:
    # Check is heading or not
    if paragraph.style.name == 'Heading 1' or paragraph.style.name == 'Heading 2':
        chunks.append("\n".join(chunk)) # strings from list chunk are joined
        #new chunk
        chunk = [paragraph.text] # Starting point
    else:
        # paragraph is not starting with a heading: append text to the current chunk
        chunk.append(paragraph.text)
chunks.append("\n".join(chunk)) # string instead of list
            

# for i, chunk in enumerate(chunks):
#     # len(chunk) = amount of alineas in the chunk
#     print(i, len(chunk), chunk[0][:50])
    
for i, chunk in enumerate(chunks):
    print(i, len(chunk), len(chunk.split()), chunk[:40].replace("\n", " "))

# print one full chunk, to check the question set
number = 8
print("\n***** chunk", number, "of", path.name, "*****\n")
print(chunks[number])