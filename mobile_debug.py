#!/usr/bin/env python3
"""
Mobile-friendly debugging route to test form submission without browser console
"""
from flask import render_template_string
from app import app

@app.route('/mobile-debug')
def mobile_debug():
    """Mobile-friendly debug page with visible logging"""
    debug_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mobile Debug - I Ching</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        #debugLog {
            background: #1a1a1a;
            color: #00ff00;
            font-family: monospace;
            font-size: 12px;
            height: 300px;
            overflow-y: auto;
            padding: 10px;
            border-radius: 5px;
        }
        .status-indicator {
            width: 20px;
            height: 20px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 10px;
        }
        .status-pending { background-color: orange; }
        .status-success { background-color: green; }
        .status-error { background-color: red; }
    </style>
</head>
<body>
    <div class="container py-4">
        <h3>Mobile Debug Interface</h3>
        
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5>Form Submission Test</h5>
                    </div>
                    <div class="card-body">
                        <form id="testForm" method="POST" action="/divination">
                            <div class="mb-3">
                                <label for="question" class="form-label">Test Question:</label>
                                <input type="text" class="form-control" id="question" name="question" value="Mobile debug test" required>
                            </div>
                            <button type="submit" class="btn btn-primary" id="submitBtn">Submit Test</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5>Debug Log</h5>
                    </div>
                    <div class="card-body">
                        <div id="debugLog"></div>
                        <div class="mt-3">
                            <div><span class="status-indicator status-pending" id="formStatus"></span><span id="statusText">Ready to test</span></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        const debugLog = document.getElementById('debugLog');
        const formStatus = document.getElementById('formStatus');
        const statusText = document.getElementById('statusText');
        
        function log(message) {
            const timestamp = new Date().toLocaleTimeString();
            debugLog.innerHTML += `[${timestamp}] ${message}\\n`;
            debugLog.scrollTop = debugLog.scrollHeight;
        }
        
        function setStatus(status, text) {
            formStatus.className = `status-indicator status-${status}`;
            statusText.textContent = text;
        }
        
        document.getElementById('testForm').addEventListener('submit', function(e) {
            log('🚀 Form submission started');
            log('📝 Question: ' + document.getElementById('question').value);
            
            setStatus('pending', 'Submitting...');
            
            const startTime = Date.now();
            
            // Track submission timing
            const timeInterval = setInterval(() => {
                const elapsed = Date.now() - startTime;
                log(`⏱️  ${(elapsed/1000).toFixed(1)}s elapsed...`);
                
                if (elapsed > 10000) {
                    log('❌ Taking too long (>10s) - possible hanging');
                    setStatus('error', 'Hanging detected');
                    clearInterval(timeInterval);
                }
            }, 2000);
            
            // Clear interval when page changes (form submits successfully)
            window.addEventListener('beforeunload', () => {
                clearInterval(timeInterval);
                log('✅ Form submitted successfully');
                setStatus('success', 'Submitted');
            });
            
            log('📤 Form data being sent to /divination');
        });
        
        log('🔧 Debug interface loaded');
        log('📱 Mobile-friendly testing enabled');
    </script>
</body>
</html>
'''
    return render_template_string(debug_template)

if __name__ == '__main__':
    print("Mobile debug route added at /mobile-debug")