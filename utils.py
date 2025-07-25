import re

def format_interpretation(text):
    """Format interpretation text from markdown to HTML"""
    if not text:
        return ""
    
    # Convert newlines to HTML breaks
    text = text.replace('\n', '<br>')
    
    # Convert **bold** to <strong>bold</strong>
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    
    # Convert *italic* to <em>italic</em>
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    
    # Convert ### headers to h5
    text = re.sub(r'^### (.*?)$', r'<h5>\1</h5>', text, flags=re.MULTILINE)
    
    # Convert ## headers to h4
    text = re.sub(r'^## (.*?)$', r'<h4>\1</h4>', text, flags=re.MULTILINE)
    
    # Convert # headers to h3
    text = re.sub(r'^# (.*?)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    
    return text

def lines_to_binary(lines):
    """Convert line types to binary representation"""
    binary = []
    for line in lines:
        if line in ['yang', 'changing_yang']:
            binary.append(1)
        else:  # yin or changing_yin
            binary.append(0)
    return binary

def binary_to_trigram(binary_lines):
    """Convert binary trigram to element name"""
    trigram_map = {
        (1, 1, 1): "Heaven",
        (0, 0, 0): "Earth", 
        (1, 0, 0): "Thunder",
        (0, 1, 1): "Wind",
        (0, 1, 0): "Water",
        (1, 0, 1): "Fire",
        (0, 0, 1): "Mountain",
        (1, 1, 0): "Lake",
    }
    return trigram_map.get(tuple(binary_lines), "Unknown")