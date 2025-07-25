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