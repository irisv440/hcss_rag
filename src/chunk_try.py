# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 20:18:13 2026

@author: irisv
"""

from pathlib import Path



# choose the document and the chunk to print
document = 2 # 1 = design_decisions.md, 2 = README.md
number = 11  # chunk number within the document

if document == 1:
    file_name = "design_decisions.md"
else:
    file_name = "README.md"

path = Path(__file__).parent.parent/"data"/file_name

with open(path, "r", encoding="utf-8") as file:
    text = file.read()
    
def chunk_markdown(text):
    chunks = text.split("\n## ")
    chunks = [chunk.strip().removesuffix("---").strip() for chunk in chunks]
    return chunks


chunks = chunk_markdown(text)

for i, chunk in enumerate(chunks):
    print(i, len(chunk), len(chunk.split()), chunk[:40].replace("\n", " "))

# print one full chunk, to check the question set
print("\n***** chunk", number, "of", path.name, "*****\n")
print(chunks[number])

# print(len(text))
# print(text[:500])
    