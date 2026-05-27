# pyrefly: ignore [missing-import]
from flask import Flask, render_template, request, jsonify
from lexer import Lexer
from parser import Parser
from semantic_analyzer import SemanticAnalyzer
from symbol_table import SymbolTable
from code_generator import CodeGenerator

app = Flask(__name__, template_folder='../frontend', static_folder='../frontend', static_url_path='')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compile', methods=['POST'])
def compile_code():
    code = request.json.get('code', '')
    
    result = {
        'tokens': [],
        'errors': [],
        'assembly': [],
        'symbols': {}
    }

    try:

        lexer = Lexer(code)
        tokens = lexer.tokenize()
        result['tokens'] = [t.to_dict() for t in tokens if t.type != 'EOF']

        parser = Parser(tokens)
        ast = parser.parse()

        symbol_table = SymbolTable()
        
        semantic_analyzer = SemanticAnalyzer(symbol_table)
        semantic_analyzer.analyze(ast)

        code_gen = CodeGenerator(symbol_table)
        assembly = code_gen.generate(ast)
        
        result['assembly'] = assembly
        result['symbols'] = symbol_table.get_all()

    except Exception as e:
        result['errors'].append(str(e))

    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)