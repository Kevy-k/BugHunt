import os
import subprocess
from flask import Flask, request, jsonify
from flask_cors import CORS

# Initialize the Flask app
app = Flask(__name__)
# Enable CORS to allow your frontend to communicate with this backend
CORS(app)

@app.route('/run-c', methods=['POST'])
def run_cpp_code():
    code = request.json.get('code', '')

    if not code:
        return jsonify({'success': False, 'error': 'No code provided.'}), 400
    source_filepath = 'temp_code.c'
    executable_filepath = 'temp_code' # No extension needed for Linux/macOS

    try:
        
        with open(source_filepath, 'w') as source_file:
            source_file.write(code)
        compile_process = subprocess.run(
            ['gcc', source_filepath, '-o', executable_filepath],
            capture_output=True, text=True, timeout=10
        )

        
        if compile_process.returncode != 0:
            return jsonify({
                'success': False,
                'error': f"Compilation Error:\n{compile_process.stderr}"
            })

        
        run_process = subprocess.run(
            [f'./{executable_filepath}'],
            capture_output=True, text=True, timeout=5 # Set a timeout for security
            
        )
        print(f"--- C Output ---\nSTDOUT:\n{run_process.stdout}\nSTDERR:\n{run_process.stderr}\n--- End C++ Output ---")

       
        if run_process.returncode != 0:
            return jsonify({
                'success': False,
                'error': f"Runtime Error:\n{run_process.stderr}"
            })

        return jsonify({
            'success': True,
            'output': run_process.stdout
        })

    except subprocess.TimeoutExpired:
        return jsonify({'success': False, 'error': 'Execution timed out.'}), 408
    except Exception as e:
        return jsonify({'success': False, 'error': f'An unexpected error occurred: {str(e)}'}), 500
    finally:
        # 5. Clean up the created files to keep the server tidy
        if os.path.exists(source_filepath):
            os.remove(source_filepath)
        if os.path.exists(executable_filepath):
            os.remove(executable_filepath)

# To run the server, execute `python backend.py` in your terminal
if __name__ == '__main__':
    # Use port 5000 by default, common for Flask development
    app.run(debug=True, port=8000)