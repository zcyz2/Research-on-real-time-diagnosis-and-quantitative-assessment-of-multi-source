import re

with open('功能需求说明书.rtf', 'r', encoding='gbk') as f:
    rtf = f.read()

# Remove RTF control words and groups
text = re.sub(r'\\[a-z]{1,32}(-?\d{1,10})?[ ]?|\\\n|\\\'[0-9a-f]{2}', '', rtf)
text = re.sub(r'[{}]', '', text)
text = re.sub(r'\n+', '\n', text)

with open('requirements_extracted.txt', 'w', encoding='utf-8') as f:
    f.write(text)

print("转换完成")
